"""Approval context belongs to the signed-in participant and does not take a slot."""

import pytest
from conftest import (
    FREE,
    ORG,
    PAID,
    PERSON_SCOPES,
    QUESTION,
    Api,
    book,
    mentee,
    rows,
    slots,
    visitor,
)

PATH = "/v1/agent/review"


def agent(user="usr_mentee", *, org=ORG, scopes=PERSON_SCOPES, azp="resana-core"):
    return Api(
        user,
        org=org,
        org_id=org,
        scope=scopes,
        azp=azp,
        aud="tajrobe",
        act={"sub": "resana-core", "agent": "resana.talent_copilot"},
        token_type="exchanged",
    )


async def test_delegation_and_both_scopes_required(db):
    body = {"action": "ask_question", "target": QUESTION}
    await visitor("POST", PATH, body, 401)
    for refused in (
        mentee,
        agent(org=None),
        agent(scopes="tajrobe.mentors:read"),
        agent(scopes="tajrobe.questions:write"),
        agent(azp="some-client"),
    ):
        await refused("POST", PATH, body, 403)
    valid = await agent()("POST", PATH, body)
    assert valid["target"] == QUESTION
    assert valid["user_id"] == "usr_mentee"
    assert valid["org_id"] == ORG
    assert valid["price_toman"] == 0
    assert valid["mentor"]
    assert valid["title"]
    assert valid["start"] is None
    await agent()("POST", PATH, body | {"target": FREE}, 404)
    await agent()("POST", PATH, body | {"mentor": "another person"}, 422)
    assert not await rows(db, "SELECT * FROM question_threads")


async def test_only_an_open_start_has_a_booking_preview_and_it_does_not_hold_it(db):
    start = (await slots())[-1]
    body = {"action": "book_session", "target": PAID, "start": start}
    offered = await agent()("POST", PATH, body)
    assert offered["minutes"] == 60
    assert offered["price_toman"] == 500_000
    assert not await rows(db, "SELECT * FROM slot_holds")
    await agent()("POST", PATH, body | {"start": "2031-01-03T14:00"}, 422)
    await agent()("POST", PATH, body | {"start": "2000-01-03T14:00Z"}, 409)
    await book(start=start)
    blocked = await agent()("POST", PATH, body, 409)
    assert blocked["code"] == "slot_unavailable"


@pytest.mark.parametrize("offering", [FREE, PAID])
async def test_only_a_booking_participant_with_same_org_sees_cancel_terms(db, offering):
    booked = await book(offering)
    body = {"action": "cancel_session", "target": booked["booking_id"]}
    await agent("usr_other")("POST", PATH, body, 404)
    await agent(org="org_other")("POST", PATH, body, 404)
    await agent(scopes="tajrobe.bookings:write")("POST", PATH, body, 403)
    shown = await agent()("POST", PATH, body)
    assert shown["role"] == "mentee"
    assert shown["code"] == booked["booking_code"]
    assert shown["unpaid"] is (offering == PAID)
    assert shown["refund_toman"] is None
    assert "pre_session_goal" not in shown
    assert "meeting_url" not in shown
    assert not await rows(db, "SELECT * FROM session_bookings WHERE status='cancelled'")


async def test_free_flag_overrides_listed_price_as_at_checkout(db):
    from uuid import UUID

    from tajrobe_api.models.offering import Offering

    item = await db.get(Offering, UUID(QUESTION))
    item.price_toman = 555000
    item.is_free = True
    await db.commit()
    shown = await agent()("POST", PATH, {"action": "ask_question", "target": QUESTION})
    assert shown["price_toman"] == 0
