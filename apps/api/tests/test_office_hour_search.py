"""Public group search never indexes a meeting link, reservation or private question."""

from datetime import UTC, datetime, timedelta

import httpx
from conftest import app, visitor
from sqlalchemy import select
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.office_hour import OfficeHour
from test_mcp import call, gateway


async def test_group_search_filters_before_paging_and_keeps_private_fields_out(db):
    mentors = list((await db.scalars(select(MentorProfile).where(MentorProfile.is_active))).all())
    mentor, inactive = mentors[:2]
    mentor.display_name = "کارشناس آبی"
    inactive.is_active = False
    now = datetime.now(UTC)

    def add(n, *, starts=24, fee=0, host=mentor, status="scheduled", taken=0):
        start = now + timedelta(hours=starts)
        item = OfficeHour(
            mentor_id=host.id,
            topic=f"گفت‌وگوی فنی {n}",
            description="راهنمای مصاحبه ۱۲۳",
            start_time_utc=start,
            end_time_utc=start + timedelta(hours=1),
            capacity=4,
            booked_count=taken,
            price_per_seat_toman=fee,
            status=status,
            meeting_url="https://meetingprivate.example.test/room",
            question_queue=[{"id": "q", "question": "hiddenqueue", "is_answered": False}],
        )
        db.add(item)
        return item

    expected = [add(idx) for idx in range(130)]
    add(130, status="cancelled")
    add(131, starts=-2)
    add(132, host=inactive)
    add(133, taken=4)
    add(134, starts=-0.25)
    paid = add(135, fee=95000)
    await db.flush()
    order = sorted(str(item.id) for item in expected)
    paid_id = str(paid.id)
    mentor_id = str(mentor.id)
    await db.commit()

    endpoint = "/v1/office-hours"
    filters = {"q": "گفتوگوی فني 123", "available": True, "price": "free"}
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as http:
        observed = []
        for offset in range(0, 151, 25):
            response = await http.get(endpoint, params={**filters, "limit": 25, "offset": offset})
            assert response.status_code == 200
            assert response.headers["x-total-count"] == "130"
            for item in response.json():
                assert not {"questions", "meeting_url", "question_queue", "user_id"} & item.keys()
                observed.append(item["id"])
        assert observed == order
    free = {**filters, "available": False}
    assert len(await visitor("GET", endpoint, params=free)) == 100
    assert len(await visitor("GET", endpoint, params={**free, "offset": 100})) == 32
    [found] = await visitor(
        "GET", endpoint, params={"q": "كارشناس آبي", "price": "paid", "mentor_id": mentor_id}
    )
    assert found["id"] == paid_id
    for term in ("hiddenqueue", "meetingprivate", "%_"):
        assert await visitor("GET", endpoint, params={"q": term}) == []
    for invalid in ({"limit": 101}, {"offset": -1}, {"q": "x" * 161}, {"price": "other"}):
        await visitor("GET", endpoint, params=invalid, expect=422)

    async with gateway() as rpc:
        first = await call(rpc, "list_group_sessions", filters)
        assert first["total"] == 130 and [i["id"] for i in first["result"]] == order[:20]
        assert "skip=20" in first["more"]
        last = await call(rpc, "list_group_sessions", {**filters, "skip": 120})
        assert [i["id"] for i in last["result"]] == order[120:] and "more" not in last
        assert "meetingprivate" not in str(last) and "hiddenqueue" not in str(last)
