"""Only Core's signatures count, and nobody reaches someone else's data."""

import pytest
from conftest import (
    FREE,
    ORG,
    STAFF_SCOPES,
    Api,
    book,
    mentee,
    mentor,
    staff,
    stranger,
    token,
    visitor,
)
from cryptography.hazmat.primitives.asymmetric import rsa

FORGED = rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.mark.parametrize(
    "claims",
    [
        {"key": FORGED},
        {"exp": 1},
        {"aud": "shafaf"},
        {"iss": "https://evil.test"},
    ],
    ids=["forged", "expired", "other-product", "other-issuer"],
)
async def test_bad_tokens_are_refused(db, claims):
    await Api("usr_mentee", **claims)("GET", "/v1/bookings", expect=401)


async def test_old_mock_sign_in_is_gone(db):
    await visitor("GET", "/v1/bookings", expect=401)
    pretend = Api(None)
    pretend.headers["Authorization"] = "Bearer mock-token-mentee"
    await pretend("GET", "/v1/bookings", expect=401)


async def test_scopes_agents_and_services(db):
    await Api("usr_mentee", scope="openid")("GET", "/v1/bookings", expect=403)
    agent = Api("usr_mentee", act={"sub": "copilot"})
    assert await agent("GET", "/v1/bookings") == []
    await agent("DELETE", "/v1/me", expect=403)
    service = Api("shafaf-api", token_type="service", aud="tajrobe")
    await service("GET", "/v1/bookings", expect=403)
    for path in ("/v1/me/calendar", "/v1/me/calendar.ics", "/v1/mentors/me/calendar.ics"):
        for client in (agent, service, Api("usr_mentee", scope="openid")):
            await client("GET", path, expect=403)


async def test_me_names_the_workspace_that_pays_and_the_sides_a_person_has(db):
    me = await mentee("GET", "/v1/me")
    assert (me["name"], me["org_id"], me["is_mentor"], me["is_staff"]) == (
        "نیلوفر",
        ORG,
        False,
        False,
    )
    assert (await Api("usr_mentee", org="org_not_theirs")("GET", "/v1/me"))["org_id"] == "org_first"
    assert (await mentor("GET", "/v1/me"))["is_mentor"]
    assert (await staff("GET", "/v1/me"))["is_staff"]


async def test_outsiders_cannot_see_a_booking(db):
    booking = await book(FREE)
    path = f"/v1/bookings/{booking['booking_id']}"
    assert (await mentee("GET", path))["role"] == "mentee"
    seen = await mentor("GET", path)
    assert seen["role"] == "mentor"
    assert seen["mentee_name"] == "Name of usr_mentee"
    for method, tail in [("GET", ""), ("GET", "/notes"), ("POST", "/join"), ("GET", "/attendance")]:
        await stranger(method, path + tail, expect=404)
    await stranger("POST", path + "/cancel", {"reason": "mischief"}, 404)


async def test_staff_desk_needs_staff_scopes(db):
    for kind in ("disputes", "reports", "payouts", "refunds"):
        await mentee("GET", f"/v1/ops/{kind}", expect=403)
        assert await staff("GET", f"/v1/ops/{kind}") == []
    assert "ops" in STAFF_SCOPES
    assert token("x")


async def test_staff_operations_recheck_current_roles_and_session(db, core):
    await mentee("GET", "/v1/ops/reports", expect=403)
    assert not core.sent("/oauth/introspect")
    assert await staff("GET", "/v1/ops/reports") == []
    path = "/v1/ops/reports/00000000-0000-0000-0000-000000000001/decide"
    for changed in ({"active": False}, {"sub": "usr_other"}, {"scope": "tajrobe.mentor:write"}):
        core.staff_grant = {"active": True, "sub": "usr_staff", "scope": STAFF_SCOPES} | changed
        assert not (await staff("GET", "/v1/me"))["is_staff"]
        await staff("GET", "/v1/ops/reports", expect=403)
        await staff("POST", path, {"notes": "Reviewed", "suspend_mentor": False}, expect=403)
    core.down = True
    await staff("GET", "/v1/ops/reports", expect=503)


async def test_public_pages_and_errors(db):
    found = await visitor("GET", "/v1/mentors?limit=2")
    assert found["total"] == 3
    assert found["items"][0]["nearest_slot_utc"]
    rest = await visitor("GET", f"/v1/mentors?limit=2&cursor={found['next_cursor']}")
    assert len(rest["items"]) == 1
    assert rest["next_cursor"] is None
    profile = await visitor("GET", f"/v1/mentors/{found['items'][0]['id']}")
    assert "user_id" not in profile
    assert "sheba_payee_id" not in profile
    assert (await visitor("GET", "/readyz"))["status"] == "ready"
    missing = await visitor("GET", "/v1/mentors/99999999-9999-9999-9999-999999999999", expect=404)
    assert missing["status"] == 404
