"""The assistant can do what the pages can, and each class of action behaves as docs/agent-actions.md says."""

from pathlib import Path

import httpx
import pytest
import yaml
from conftest import FREE, MARYAM, PAID, token
from mcp.server.mcpserver.exceptions import ToolError
from sqlalchemy import text
from tajrobe_api.main import app
from tajrobe_api.mcp.actions import ACTIONS, COVERED, NO_TOOL, ROUTES, inputs, table, tools
from tajrobe_api.mcp.address import address
from test_mcp import GOAL, call, gateway, starts

AGENT = {
    "act": {"sub": "resana-core", "agent": "talent_copilot", "run": "run_1"},
    "token_type": "exchanged",
    "azp": "resana-core",
    "org_id": "org_payer",
}
OUTSIDE = {**AGENT, "azp": "somebody-elses-app"}
MENTOR = "aaaaaaaa-0000-4000-8000-000000000000"
# values that would lead to another address
BAD = ("../", "x/../../other", "%2e%2e%2f", "a/b", "a?b", "a#b", ".", "..", "")


def test_every_action_of_the_api_has_a_tool_or_a_reason():
    served = {
        f"{method.upper()} {path}"
        for path, item in app.openapi()["paths"].items()
        for method in item
        if path.startswith("/v1/") and path != "/v1/health"
    }
    named = [action.route for action in ACTIONS]
    assert len(named) == len(set(named))
    assert served == set(ROUTES)
    assert served == {*named, *COVERED, *NO_TOOL}
    assert not set(named) & {*COVERED, *NO_TOOL}


def test_the_table_and_the_manifest_say_the_same():
    assert Path("docs/agent-actions.md").read_text() == table()
    assert yaml.safe_load(Path("deploy/resana/product.yaml").read_text())["tools"] == tools()


async def test_the_input_comes_from_the_route(db):
    async with gateway() as rpc:
        listed = {t["name"]: t for t in (await rpc("tools/list", {}))["tools"]}
    dispute = listed["open_session_dispute"]["inputSchema"]
    assert set(dispute["required"]) == {"session_id", "reason", "details"}
    assert dispute["properties"]["reason"]["maxLength"] == 100
    assert "sheba_payee_id" not in listed["update_mentor_profile"]["inputSchema"]["properties"]
    assert set(listed["prepare_session"]["inputSchema"]["required"]) == {
        "session_id",
        "situation",
        "questions",
    }
    assert all(len(t["description"]) > 20 for t in listed.values())


async def book(rpc) -> str:
    times = await call(rpc, "get_mentor_slots", {"offering_id": FREE})
    booked = await call(
        rpc,
        "book_session",
        {"offering_id": FREE, "start": starts(times)[-1], "goal": GOAL},
    )
    return booked["session_id"]


async def test_a_change_of_ones_own_acts_and_names_its_undo(db, core):
    core.policy = "allow"
    async with gateway() as rpc:
        mentor = (await call(rpc, "find_mentors", {"limit": 1}))["mentors"][0]["mentor_id"]
        refused = await call(rpc, "wait_for_mentor", {"mentor_id": mentor}, **AGENT)
        assert "times_open" in refused  # a waiting list is for a mentor with no open times
        await db.execute(text("UPDATE availability_rules SET day_of_week = day_of_week + 100"))
        await db.commit()
        done = await call(rpc, "wait_for_mentor", {"mentor_id": mentor}, **AGENT)
        assert (done["status"], done["undo"]) == ("ok", "stop_waiting_for_mentor")
        assert done["link"].endswith(f"/mentors/{mentor}")
        again = await call(rpc, "is_waiting_for_mentor", {"mentor_id": mentor}, **AGENT)
        assert again["result"] == {"waiting": True}


async def test_an_action_that_reaches_somebody_waits_for_a_yes(db, core):
    async with gateway() as rpc:
        session = await book(rpc)
        wanted = {"session_id": session, "reason": "برنامه‌ام تغییر کرد"}
        asked = await call(rpc, "cancel_session", wanted, **AGENT)
        assert asked["status"] == "pending_approval"
        sent = core.sent("/approvals")[-1]
        assert sent["action"] == "tajrobe.cancel_session"
        assert sent["payload"] == wanted
        question = core.sent("/policies/check")[-1]
        assert (question["arguments"], question["run_id"]) == (wanted, "run_1")
        state = (await call(rpc, "get_session", {"session_id": session}))["result"]["status"]
        assert not state.startswith("cancel")
        core.policy = "deny"
        assert "forbidden" in await call(rpc, "cancel_session", wanted, **AGENT)
        core.policy = "allow"  # Core answers this once, after the person agreed
        done = await call(rpc, "cancel_session", wanted, **AGENT)
        assert done["result"]["status"].startswith("cancel")
        assert done["link"].endswith(f"/sessions/{session}")


async def test_a_final_action_only_gives_the_page(db, core):
    core.policy = "allow"
    async with gateway() as rpc:
        session = await book(rpc)
        before = (await call(rpc, "get_session", {"session_id": session}))["result"]["status"]
        answer = await call(rpc, "complete_session", {"session_id": session}, **AGENT)
        assert answer["status"] == "needs_person"
        assert answer["link"].endswith(f"/sessions/{session}")
        after = (await call(rpc, "get_session", {"session_id": session}))["result"]["status"]
        assert after == before
        assert (await call(rpc, "delete_my_data", **AGENT))["link"].endswith("/account")
        assert (await call(rpc, "list_my_sessions"))["sessions"]


async def test_the_rights_are_those_of_the_page(db, core):
    core.policy = "allow"
    async with gateway() as rpc:
        session = await book(rpc)
        # another person gets the page's own 404, and an action without its scope never asks anybody
        other = await call(rpc, "get_session", {"session_id": session}, who="usr_other")
        assert "Booking not found" in other and "Nothing was changed" in other
        asked = len(core.sent("/approvals")) + len(core.sent("/policies/check"))
        refused = await call(
            rpc,
            "cancel_session",
            {"session_id": session, "reason": "نمی‌خواهم"},
            scope="tajrobe.bookings:read",
            **AGENT,
        )
        assert "Missing scope tajrobe.bookings:write" in refused
        assert len(core.sent("/approvals")) + len(core.sent("/policies/check")) == asked
        assert "Missing scope" in await call(rpc, "list_staff_reports")
        assert "unauthenticated" in await call(rpc, "get_my_account", who=None)
        assert "not_found" in await call(rpc, "get_mentor", {"mentor_id": MENTOR})


async def test_an_agent_still_cannot_use_the_page_routes_directly(db):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://t"
    ) as http:
        answer = await http.put(
            f"/v1/mentors/{MENTOR}/waiting",
            headers={"Authorization": f"Bearer {token('usr_mentee', **AGENT)}"},
        )
    assert answer.status_code == 403


async def test_an_outside_app_cannot_do_what_is_the_persons_own(db, core):
    """What Resana's assistant may do through the gate stays closed to every other client."""
    core.policy = "allow"
    async with gateway() as rpc:
        mentor = (await call(rpc, "find_mentors", {"limit": 1}))["mentors"][0]["mentor_id"]
        for claims in (
            OUTSIDE,
            {**AGENT, "act": {"sub": "agent:x", "act": {"sub": "resana-core"}}},
        ):
            refused = await call(rpc, "wait_for_mentor", {"mentor_id": mentor}, **claims)
            assert isinstance(refused, str) and "Only a person can do this" in refused
        waiting = await call(rpc, "is_waiting_for_mentor", {"mentor_id": mentor}, **AGENT)
        assert waiting["result"] == {"waiting": False}


async def test_keys_and_bank_accounts_are_never_in_an_answer(db, core):
    core.policy = "allow"
    async with gateway() as rpc:
        hours = await call(rpc, "get_my_mentor_hours", who=MARYAM)
        assert hours["result"]["rules"] and "calendar_feed_url" not in hours["result"]
        profile = (await call(rpc, "get_my_mentor_profile", who=MARYAM, **AGENT))["result"]
        assert profile["display_name"] and "sheba_payee_id" not in profile
        # one field changes and the others stay
        changed = await call(
            rpc,
            "update_offering",
            {"offering_id": PAID, "price_toman": 600_000},
            who=MARYAM,
            **AGENT,
        )
        assert changed["result"]["price_toman"] == 600_000
        assert changed["result"]["title"]


def sample(schema: dict) -> object:
    if "enum" in schema:
        return schema["enum"][0]
    plain = {"boolean": True, "integer": 1, "array": [], "object": {}}
    return MENTOR if schema.get("format") == "uuid" else plain.get(schema.get("type"), "x")


async def test_no_id_leads_to_another_address(db, core, monkeypatch):
    """Refused before the person is asked, and no route is reached."""
    reached = []
    real = httpx.AsyncClient.request

    async def watched(self, method, url, **more):
        if self.base_url.host == "tajrobe":  # a tool calls a route; the test itself calls localhost
            reached.append((method, url))
        return await real(self, method, url, **more)

    monkeypatch.setattr(httpx.AsyncClient, "request", watched)
    with_path = [(a, f.name) for a in ACTIONS for f in inputs(a) if f.place == "path"]
    assert ("mark_group_question_answered", "question_id") in [(a.name, f) for a, f in with_path]
    async with gateway() as rpc:
        listed = {t["name"]: t["inputSchema"] for t in (await rpc("tools/list", {}))["tools"]}
        for action, name in with_path:
            schema = listed[action.name]
            good = {k: sample(schema["properties"][k]) for k in schema["required"]}
            for bad in BAD:
                said = await call(rpc, action.name, good | {name: bad}, **AGENT)
                assert isinstance(said, str), (action.name, name, bad, said)
                assert name in said, (action.name, name, bad, said)
    assert reached == []
    assert not [p for _, p, _ in core.calls if p.startswith(("/policies", "/approvals"))]


@pytest.mark.parametrize("bad", BAD)
def test_an_address_takes_only_ids(bad):
    assert address("/a/{one_id}/b", {"one_id": MENTOR}) == f"/a/{MENTOR}/b"
    with pytest.raises(ToolError, match="one_id"):
        address("/a/{one_id}/b", {"one_id": bad})
