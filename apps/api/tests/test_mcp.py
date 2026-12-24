"""The tools of server.py, called the way Core's gateway calls them."""

import json
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
import yaml
from conftest import FREE, MARYAM, PAID, QUESTION, book, rows, token
from sqlalchemy import text
from tajrobe_api.database import async_session_factory
from tajrobe_api.mcp.server import build_mcp

MANIFEST = yaml.safe_load(Path("deploy/resana/product.yaml").read_text())
GOAL = "آماده‌شدن برای مصاحبهٔ فنی"


@asynccontextmanager
async def gateway():
    server, app = build_mcp(async_session_factory)
    async with (
        server.session_manager.run(),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://localhost:9360"
        ) as http,
    ):

        async def rpc(method, params, who="usr_mentee", key=None, **claims):
            headers = {"Accept": "application/json, text/event-stream", "X-Resana-Org": "org_payer"}
            if who:
                headers["Authorization"] = f"Bearer {token(who, **claims)}"
            if key:
                headers["Idempotency-Key"] = key
            body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
            r = await http.post("/", json=body, headers=headers)
            assert r.status_code == 200, r.text
            return r.json()["result"]

        yield rpc


async def call(rpc, name, _args=None, **claims):
    result = await rpc("tools/call", {"name": name, "arguments": _args or {}}, **claims)
    text = result["content"][0]["text"]
    return text if result.get("isError") else json.loads(text)


def starts(times):
    """As ``book_session`` takes them."""
    return [f"{d['day']}T{t}{d['utc_offset']}" for d in times["days"] for t in d["times"]]


async def test_tools_match_the_manifest(db):
    async with gateway() as rpc:
        listed = {t["name"] for t in (await rpc("tools/list", {}))["tools"]}
    assert listed == set(MANIFEST["tools"])


async def test_the_same_key_acts_once_and_brings_the_same_answer(db):
    """Core sends the key again when nobody knows how the first call ended."""
    async with gateway() as rpc:
        times = await call(rpc, "get_mentor_slots", {"offering_id": FREE})
        given = {"offering_id": FREE, "start": starts(times)[-1], "goal": GOAL}
        first = await call(rpc, "book_session", given, key="run_1:call_1")
        assert isinstance(first, dict), first
        assert await call(rpc, "book_session", given, key="run_1:call_1") == first
        [kept] = await rows(db, "SELECT * FROM agent_calls")
        assert first["session_id"] not in kept["answer"]
        assert len(await rows(db, "SELECT id FROM session_bookings")) == 1
        other = given | {"goal": GOAL + "!"}
        assert "key_used" in await call(rpc, "book_session", other, key="run_1:call_1")
        # refused, so nothing was done: the same key may act later
        assert "slot" in await call(rpc, "book_session", given, key="run_1:call_2")
        assert len(await rows(db, "SELECT id FROM agent_calls")) == 1


async def test_a_person_finds_and_books(db):
    async with gateway() as rpc:
        assert "unauthenticated" in await call(rpc, "find_mentors", who=None)
        assert "forbidden" in await call(rpc, "find_mentors", scope="openid")
        found = await call(rpc, "find_mentors", {"limit": 3})
        assert len(found["mentors"]) == 3
        times = await call(rpc, "get_mentor_slots", {"offering_id": PAID})
        start = starts(times)[-1]
        booked = await call(
            rpc, "book_session", {"offering_id": PAID, "start": start, "goal": GOAL}
        )
        assert booked["status"] == "awaiting_payment"
        assert booked["payment_link"].startswith("https://core.test/pay/")
        taken = await call(
            rpc,
            "book_session",
            {"offering_id": PAID, "start": start, "goal": GOAL},
            who="usr_other",
        )
        assert "slot" in taken
        mine = await call(rpc, "list_my_sessions")
        assert mine["sessions"][0]["session_id"] == booked["session_id"]
        assert (await call(rpc, "list_my_sessions", who="usr_other"))["sessions"] == []


async def test_an_agent_waits_for_a_person(db, core):
    question = {"offering_id": QUESTION, "question": "چطور نمونه‌کارم را کوتاه کنم؟"}
    agent = {"act": {"sub": "talent_copilot"}}
    async with gateway() as rpc:
        asked = await call(rpc, "ask_question", question, **agent)
        assert asked["status"] == "pending_approval"
        core.policy = "deny"
        assert "forbidden" in await call(rpc, "ask_question", question, **agent)
        core.down = True
        assert "unavailable" in await call(rpc, "ask_question", question, **agent)
        core.down, core.policy = False, "allow"
        sent = await call(rpc, "ask_question", question, **agent)
        assert (sent["status"], sent["question_status"]) == ("ok", "pending")


async def test_open_times_of_any_day_can_be_seen_and_a_named_time_needs_no_search(db):
    agent = {"act": {"sub": "talent_copilot"}}
    async with gateway() as rpc:

        async def look(**given):
            return await call(rpc, "get_mentor_slots", {"offering_id": FREE, **given})

        whole = await look(days="60", day="null")
        every = starts(whole)
        assert len(every) > 40  # the old answer ended here and did not say so
        assert "not_shown" not in whole
        assert len(json.dumps(whole)) < 11_000
        last = whole["days"][-1]["day"]
        assert starts(await look(day=last)) == [s for s in every if s.startswith(last)]
        few = await look(days=1)
        left = few["not_shown"]
        assert left["open_times"] == len(every) - len(starts(few))
        assert left["from_day"] == whole["days"][1]["day"]
        assert starts(await look(from_day=left["from_day"], days=60)) == every[len(starts(few)) :]
        none = await look(day="2020-01-01")
        assert none["days"] == []
        assert none["nearest_open_days"] == [whole["days"][0]["day"]]

        given = {"offering_id": FREE, "goal": GOAL}
        asked = await call(rpc, "book_session", given | {"start": every[-1]}, **agent)
        assert asked["status"] == "pending_approval"
        # nobody is asked about a time that is not open, or that is read an offset apart
        closed = await call(rpc, "book_session", given | {"start": f"{last}T03:07+03:30"}, **agent)
        assert "slot_unavailable" in closed
        assert next(s for s in every if s.startswith(last))[:16] in closed
        assert "UTC offset" in await call(
            rpc, "book_session", given | {"start": every[-1][:16]}, **agent
        )
    assert await rows(db, "SELECT id FROM slot_holds") == []


async def test_a_list_reads_on_and_says_how_much_is_left(db):
    async with gateway() as rpc:
        for offering in (
            FREE,
            FREE,
            PAID,
        ):  # two free sessions ahead are the most one person may have
            times = await call(rpc, "get_mentor_slots", {"offering_id": offering})
            booked = await call(
                rpc,
                "book_session",
                {"offering_id": offering, "start": starts(times)[-1], "goal": GOAL},
            )
            assert "session_id" in booked, booked
        first = await call(rpc, "list_my_sessions", {"limit": 2})
        rest = await call(rpc, "list_my_sessions", {"limit": 2, "skip": 2})
        assert first["more"] == "1 more: call again with skip=2"
        assert (len(first["sessions"]), len(rest["sessions"]), "more" in rest) == (2, 1, False)
        groups = await call(rpc, "list_group_sessions", {"limit": "100", "mentor_id": "null"})
        assert groups["total"] == len(groups["result"])


async def test_the_workspace_search_finds_what_this_person_may_open(db):
    booked = (await book(FREE))["booking_id"]
    await db.execute(text("UPDATE offerings SET title = 'مرور سیستم‌های توزیع‌شدهٔ ۱۲'"))
    await db.execute(text("UPDATE session_bookings SET mentee_name = 'پروانه'"))
    await db.commit()

    async def look(q, who="usr_mentee", limit=20, **claims):
        found = await call(rpc, "search_records", {"q": q, "limit": limit}, who=who, **claims)
        assert all(set(i) == {"id", "kind", "title", "note", "url"} for i in found["items"])
        return found

    async with gateway() as rpc:
        for typed in ("سيستم هاي توزيع", "سیستمهای", "توزیع‌شده 12", "۱۲ مرور"):
            found = [i for i in (await look(typed))["items"] if i["kind"] == "session"]
            assert [i["id"] for i in found] == [booked], typed
            assert found[0]["url"].endswith(f"/sessions/{booked}")
        assert GOAL not in json.dumps(await look("مرور"), ensure_ascii=False)
        assert not [i for i in (await look("مرور", "usr_other"))["items"] if i["kind"] == "session"]
        mentors_side = (await look("پروانه", MARYAM))["items"]
        assert [(i["id"], i["note"]) for i in mentors_side] == [(booked, "پروانه")]
        assert (await look("پروانه"))["total"] == 0  # only the mentor's side shows this name
        without = await look("مرور", scope="tajrobe.reviews:write")
        assert without == {"total": 0, "items": []}  # no right, no error and no hint
        only = await look("مرور", scope="tajrobe.questions:read")
        assert only["total"] == 0
        assert await look("؟!") == {"total": 0, "items": []}
        every = await look("مرور", limit=1)
        assert len(every["items"]) == 1 <= every["total"]
    await book(FREE)
    async with gateway() as rpc:
        assert (await look("مرور", limit=1, scope="tajrobe.bookings:read"))["total"] == 2
        args = {"q": "مرور", "limit": 1}
        first = await call(rpc, "search_records", args, scope="tajrobe.bookings:read")
        rest = {**args, "cursor": first["next_cursor"]}
        last = await call(rpc, "search_records", rest, scope="tajrobe.bookings:read")
        assert first["items"][0]["id"] != last["items"][0]["id"]
        assert last["total"] == 2 and not last.get("next_cursor")
        outsider = await call(
            rpc, "search_records", rest, who="usr_other", scope="tajrobe.bookings:read"
        )
        assert outsider == {"total": 0, "items": []}
        code = (
            await db.execute(text("SELECT booking_code FROM session_bookings LIMIT 1"))
        ).scalar_one()
        result = await look(code, scope="tajrobe.bookings:read")
        assert result["total"] == 1 and code not in str(result)
        match = result["items"][0]["id"]
        # The text of another visible record is not evidence of a booking.
        await db.execute(text("UPDATE offerings SET title=:code"), {"code": code})
        await db.commit()
        assert (await look(code, limit=1, scope="tajrobe.bookings:read"))[
            "exact_session_id"
        ] == match
        args = {"q": code.lower(), "booking_only": True}
        owned = await call(rpc, "search_records", args, scope="tajrobe.bookings:read")
        assert owned["exact_session_id"] == match
        assert [item["id"] for item in owned["items"]] == [match]
        for who, scope, q in (
            ("usr_other", "tajrobe.bookings:read", code),
            ("usr_mentee", "tajrobe.questions:read", code),
            ("usr_mentee", "tajrobe.bookings:read", code[:-1]),
        ):
            private = await call(rpc, "search_records", {**args, "q": q}, who=who, scope=scope)
            assert private == {"total": 0, "items": []}
