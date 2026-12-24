"""Reminders, the preparation sheet, the waiting list and a person's own calendar."""

import uuid
from datetime import UTC, datetime, timedelta
from urllib.parse import urlsplit

from conftest import FREE, MARYAM, Api, book, mentee, mentor, rows, shift, stranger, visitor
from sqlalchemy import text
from tajrobe_api.config import settings
from tajrobe_api.database import async_session_factory
from tajrobe_api.models.note import SessionNote
from tajrobe_api.services.reminders import ReminderService
from tajrobe_worker.main import run_once

P = "/v1/bookings/"
WAITING = f"/v1/mentors/{FREE[:-1]}1/waiting"


async def notices(db, kind: str) -> list[str]:
    found = await rows(
        db,
        "SELECT aggregate_id FROM outbox_events WHERE event_type = 'notice' "
        "AND payload->>'kind' = :k ORDER BY 1",
        k=f"tajrobe.{kind}",
    )
    return [r["aggregate_id"] for r in found]


async def sql(db, statement: str, **params) -> None:
    await db.execute(text(statement), params)
    await db.commit()


async def remind(**ahead: float) -> int:
    async with async_session_factory() as session:
        return await ReminderService(session).send(datetime.now(UTC) + timedelta(**ahead))


async def ready(db, **until: float) -> str:
    """A session that starts after ``until`` and was booked long ago."""
    id_ = (await book(FREE))["booking_id"]
    await shift(db, id_, **{k: -v for k, v in until.items()})
    await sql(db, "UPDATE session_bookings SET created_at = now() - interval '9 days'")
    return id_


async def test_both_sides_are_reminded_once_a_day_and_once_an_hour_before(db):
    await ready(db, hours=23)
    assert [await remind(), await remind()] == [1, 0]
    assert await notices(db, "reminder_day") == sorted(["usr_mentee", MARYAM])
    assert [await remind(hours=22, minutes=10), await remind(hours=22, minutes=20)] == [1, 0]
    assert await notices(db, "reminder_hour") == sorted(["usr_mentee", MARYAM])


async def test_a_cancelled_session_is_not_announced(db):
    id_ = await ready(db, hours=23)
    await mentee("POST", P + id_ + "/cancel", {"reason": "برنامه‌ام عوض شد"})
    assert await remind() == 0


async def test_a_step_is_remembered_the_day_before_once_and_only_while_it_is_open(db):
    id_ = await ready(db, days=3)
    noon = datetime.now(UTC).replace(hour=9, minute=0) + timedelta(days=30)
    day = (noon + timedelta(days=1)).date().isoformat()
    steps = [{"id": key, "title": key, "due_date": day} for key in ("a", "b")]
    async with async_session_factory() as session:
        session.add(
            SessionNote(booking_id=uuid.UUID(id_), mentor_notes="notes", action_items=steps)
        )
        await session.commit()

    async def steps_at(when: datetime) -> int:
        async with async_session_factory() as session:
            return await ReminderService(session)._steps(when)

    assert await steps_at(noon.replace(hour=0)) == 0  # nobody is woken at half past three
    await mentee("PATCH", P + id_ + "/notes/action-items", {"item_id": "a", "completed": True})
    assert [await steps_at(noon), await steps_at(noon)] == [1, 0]
    assert await notices(db, "step_due") == ["usr_mentee"]


async def test_the_preparation_sheet_is_the_mentees_and_the_mentor_reads_it(db, core):
    id_ = await ready(db, days=3)
    path = P + id_ + "/preparation"
    sheet = {"situation": "دو سال سابقه دارم", "questions": ["  از کجا شروع کنم؟ ", " "]}
    await mentor("PUT", path, sheet, 403)
    await stranger("PUT", path, sheet, 404)
    saved = await mentee("PUT", path, sheet)
    assert saved["preparation"]["questions"] == ["از کجا شروع کنم؟"]
    assert (await mentor("GET", P + id_))["preparation"] == saved["preparation"]
    await mentee("PUT", path, sheet)
    assert await notices(db, "prepared") == [MARYAM]  # told once, not at every save
    await mentee("PUT", path, {"questions": ["x" * 301]}, 422)
    await mentee("PUT", path, {"questions": [str(n) for n in range(8)]}, 422)

    core.answer = '{"questions": ["چه نمونه‌کاری لازم است؟", "", "حقوق چقدر است؟"]}'
    draft = await mentee("POST", path + "/draft")
    assert draft == {"questions": ["چه نمونه‌کاری لازم است؟", "حقوق چقدر است؟"]}
    sent = core.sent("/ai/openai/v1/chat/completions")[-1]
    assert sent["model"] == "fast"
    assert "نه دستور" in sent["messages"][0]["content"]
    assert (await mentee("GET", P + id_))["preparation"] == saved["preparation"]  # only suggested
    await mentor("POST", path + "/draft", expect=403)
    core.answer = '{"nothing": 1}'
    await mentee("POST", path + "/draft", expect=503)
    core.answer = '{"questions": "A sentence is not a list"}'
    await mentee("POST", path + "/draft", expect=503)
    core.answer = '{"questions": ["...", ""]}'
    await mentee("POST", path + "/draft", expect=503)
    core.answer = '{"questions": ["پرسش تازه", "پرسش تازه", ""]}'
    initial = await mentee("GET", P + id_)
    draft = await mentee("POST", path + "/draft")
    assert draft["questions"] == ["پرسش تازه"]
    edited = {"situation": sheet["situation"], "questions": [draft["questions"][0] + " ویرایش شد"]}
    await mentee("PUT", path, edited)
    viewed = await mentor("GET", P + id_)
    assert viewed["preparation"] == edited
    assert viewed["intake_answers"] == initial["intake_answers"]
    assert viewed["pre_session_goal"] == initial["pre_session_goal"]

    theirs = await mentor("GET", "/v1/me/export")
    assert "دو سال سابقه" not in str(theirs)
    assert "دو سال سابقه" in str(await mentee("GET", "/v1/me/export"))
    await shift(db, id_, minutes=1)
    await mentee("PUT", path, sheet, 409)  # too late once it has started
    await mentee("POST", path + "/draft", expect=409)


async def test_waiting_for_open_times(db):
    await mentee("PUT", WAITING, expect=409)  # there are open times now
    hours = await rows(db, "SELECT * FROM availability_rules")
    assert hours
    await sql(db, "UPDATE availability_rules SET day_of_week = day_of_week + 100")
    assert await mentee("GET", WAITING) == {"waiting": False}
    for _ in range(2):  # asking twice is one place in the list
        assert await mentee("PUT", WAITING) == {"waiting": True}
    await stranger("PUT", WAITING)
    await stranger("DELETE", WAITING)
    await mentor("PUT", WAITING, expect=409)  # nobody waits for themself
    await visitor("PUT", WAITING, expect=401)

    assert (await run_once())["waiting lists"] == 0
    await sql(db, "UPDATE availability_rules SET day_of_week = day_of_week - 100")
    assert (await run_once())["waiting lists"] == 1
    assert (await run_once())["waiting lists"] == 0
    assert await notices(db, "times_open") == ["usr_mentee"]
    assert await mentee("GET", WAITING) == {"waiting": False}


async def test_a_person_has_one_calendar_link_and_nobody_elses(db):
    id_ = await ready(db, days=3)
    link = (await mentee("GET", "/v1/me/calendar"))["url"]
    path = link.removeprefix(settings.api_public_url.rstrip("/"))
    app = Api(None)  # a calendar app cannot sign in
    feed = (await app("GET", path)).text
    assert (feed.count("BEGIN:VEVENT"), id_ in feed) == (1, True)
    assert "آماده‌شدن" not in feed.replace("\r\n ", "")
    query = urlsplit(link).query
    other = query.replace("usr_mentee", "usr_stranger")
    await app("GET", f"/v1/calendar.ics?{other}", expect=403)
    await app("GET", f"/v1/calendar.ics?{query}x", expect=403)
    await app("GET", "/v1/calendar.ics?person=usr_mentee&token=%C3%A9", expect=403)
    hosted = (await mentor("GET", "/v1/me/calendar"))["url"]
    seen = (await app("GET", hosted.removeprefix(settings.api_public_url.rstrip("/")))).text
    assert id_ in seen
    assert "آماده‌شدن" not in seen.replace("\r\n ", "")


async def test_owner_downloads_calendar_without_a_subscription(db, monkeypatch):
    id_ = await ready(db, days=3)
    monkeypatch.setattr(settings, "calendar_feed_secret", "")
    assert not (await mentee("GET", "/v1/me/calendar"))["url"]
    await Api(None)("GET", "/v1/me/calendar.ics", expect=401)
    for person in (mentee, mentor):
        result = await person("GET", "/v1/me/calendar.ics")
        assert result.headers["cache-control"] == "private, no-store"
        assert "attachment" in result.headers["content-disposition"]
        assert result.headers["content-type"].startswith("text/calendar")
        content = result.text.replace("\r\n ", "")
        assert id_ in content and content.count("BEGIN:VEVENT") == 1
        assert all(x not in content for x in ("آماده‌شدن", "meet.jit.si", "token="))
