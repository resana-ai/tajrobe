"""Short questions, recordings, and group sessions."""

import asyncio
from datetime import UTC, datetime, timedelta

from conftest import QUESTION, SARA, Api, mentee, mentor, pay, rows, staff, stranger, visitor
from sqlalchemy import text
from tajrobe_api.database import async_session_factory
from tajrobe_api.services.core_client import get_core_client
from tajrobe_worker.main import JOBS, run_once

sara = Api(SARA)
ASK = {"offering_id": QUESTION, "question_text": "چطور نمونه‌کارم را کوتاه کنم؟"}


async def test_questions_page_preserves_recipient_and_order(db):
    for _ in range(2):
        await mentee("POST", "/v1/questions", ASK, 201)
    all_mine = await mentee("GET", "/v1/questions")
    assert len(all_mine) == 2
    assert await mentee("GET", "/v1/questions?limit=1&offset=1") == all_mine[1:]
    hosted = await sara("GET", "/v1/questions?role=mentor&limit=1&offset=1")
    assert [q["id"] for q in hosted] == [all_mine[1]["id"]]
    assert await stranger("GET", "/v1/questions?limit=1&offset=1") == []
    await mentee("GET", "/v1/questions?limit=101", expect=422)


async def change(db, sql):
    await db.execute(text(sql))
    await db.commit()


async def upload(who, kind="audio/webm", name="voice.webm"):
    return await who("POST", "/v1/files", expect=201, files={"file": (name, b"data", kind)})


async def test_a_free_question_is_answered(db):
    asked = await mentee("POST", "/v1/questions", ASK, 201)
    path = f"/v1/questions/{asked['id']}"
    assert asked["status"] == "pending"
    await stranger("GET", path, expect=404)
    await mentee("POST", path + "/answer", {"answer_text": "myself"}, 403)
    await sara("POST", path + "/answer", {}, 422)
    await sara("POST", path + "/answer", {"answer_text": "سه پروژهٔ مرتبط کافی است."})
    seen = await mentee("GET", path)
    assert (seen["status"], seen["answer_text"]) == ("answered", "سه پروژهٔ مرتبط کافی است.")
    await sara("POST", path + "/decline", {"reason": "too late"}, 409)
    [event] = await rows(db, "SELECT payload FROM outbox_events WHERE event_type LIKE 'tajrobe.%'")
    assert event["payload"]["type"] == "tajrobe.question.answered"
    assert "answer_text" not in event["payload"]["data"]


async def test_monthly_limit_comes_from_the_plan(db, core):
    core.limits = {"questions_per_month": 1}
    await mentee("POST", "/v1/questions", ASK, 201)
    assert (await mentee("POST", "/v1/questions", ASK, 409))["code"] == "question_limit"
    core.limits = {"questions_per_month": None}
    await mentee("POST", "/v1/questions", ASK, 201)


async def test_a_paid_question_nobody_answers_is_owed_back(db):
    await change(
        db, f"UPDATE offerings SET price_toman = 80000, is_free = false WHERE id = '{QUESTION}'"
    )
    asked = await mentee("POST", "/v1/questions", ASK, 201)
    assert asked["status"] == "awaiting_payment"
    assert asked["checkout_url"]
    assert await sara("GET", "/v1/questions?role=mentor") == []
    await pay(db, "question_threads", asked["id"], 80_000)
    assert len(await sara("GET", "/v1/questions?role=mentor")) == 1
    await change(db, "UPDATE question_threads SET deadline_at_utc = now()")
    await run_once()
    assert (await mentee("GET", f"/v1/questions/{asked['id']}"))["status"] == "expired"
    [refund] = await staff("GET", "/v1/ops/refunds")
    assert (refund["ref_type"], refund["amount_toman"]) == ("question", 80_000)


async def test_spoken_questions(db, core):
    mine = await upload(mentee)
    theirs = await upload(stranger)
    paper = await upload(mentee, "application/pdf", "cv.pdf")
    await mentee("POST", "/v1/files", expect=422, files={"file": ("a.exe", b"x", "application/x")})
    spoken = {"offering_id": QUESTION}
    await mentee("POST", "/v1/questions", spoken, 422)
    for bad, code in ((theirs, 404), (paper, 422)):
        body = spoken | {"question_audio_file_id": bad["file_id"]}
        await mentee("POST", "/v1/questions", body, code)
    body = spoken | {"question_audio_file_id": mine["file_id"]}
    asked = await mentee("POST", "/v1/questions", body, 201)
    path = f"/v1/questions/{asked['id']}"
    await run_once()
    assert (await sara("GET", path))["question_transcript"] == "متن پرسش"
    assert (await sara("GET", path + "/audio/question"))["url"].startswith("https://files.")
    await stranger("GET", path + "/audio/question", expect=404)
    await sara("GET", path + "/audio/answer", expect=404)


async def test_failed_speech_outputs_never_become_transcripts(db, core, monkeypatch):
    mine = await upload(mentee)
    body = {"offering_id": QUESTION, "question_audio_file_id": mine["file_id"]}
    asked = await mentee("POST", "/v1/questions", body, 201)
    path = f"/v1/questions/{asked['id']}"
    previous = core._reply
    failed = iter([{"text": "  "}, {"text": None}, {"text": ["malformed"]}])

    def reply(method, url):
        return next(failed) if url == "/ai/audio/transcriptions" else previous(method, url)

    monkeypatch.setattr(core, "_reply", reply)
    for remainder in (2, 1, 0):
        assert (await run_once())["transcripts"] == 0
        question = await sara("GET", path)
        assert question["question_transcript"] is None
        assert question["transcript_status"] == ("waiting" if remainder else "unavailable")
    assert (await run_once())["transcripts"] == 0
    assert len(core.sent("/ai/audio/transcriptions")) == 3
    assert (await sara("GET", path + "/audio/question"))["url"].startswith("https://files.")


async def test_spoken_question_recovers_after_an_outage(db, core):
    mine = await upload(mentee)
    body = {"offering_id": QUESTION, "question_audio_file_id": mine["file_id"]}
    asked = await mentee("POST", "/v1/questions", body, 201)
    route = "/ai/audio/transcriptions"
    core.refuse[route] = 503
    assert (await run_once())["transcripts"] == 0
    core.refuse.pop(route)
    assert (await run_once())["transcripts"] == 1
    assert (await run_once())["transcripts"] == 0
    loaded = await sara("GET", f"/v1/questions/{asked['id']}")
    assert loaded["question_transcript"] == "متن پرسش"
    assert loaded["transcript_status"] == "ready"
    assert len(core.sent(route)) == 2


async def test_slow_speech_neither_locks_a_mentor_reply_nor_publishes_a_late_result(db, monkeypatch):
    mine = await upload(mentee)
    body = {"offering_id": QUESTION, "question_audio_file_id": mine["file_id"]}
    asked = await mentee("POST", "/v1/questions", body, 201)
    path = f"/v1/questions/{asked['id']}"
    started, release = asyncio.Event(), asyncio.Event()

    async def slow(*, file_id):
        assert not started.is_set() and file_id == mine["file_id"]
        started.set()
        await release.wait()
        return "پاسخ دیرهنگام"

    async def work():
        async with async_session_factory() as session:
            return await JOBS["transcripts"](session)

    monkeypatch.setattr(get_core_client(), "transcribe", slow)
    task = asyncio.create_task(work())
    try:
        await asyncio.wait_for(started.wait(), 5)
        assert await work() == 0
        reply = sara("POST", path + "/answer", {"answer_text": "صدای شما را شنیدم"})
        assert (await asyncio.wait_for(reply, 2))["status"] == "answered"
    finally:
        release.set()
        completed = await task
    assert completed == 0
    assert (await mentee("GET", path))["question_transcript"] is None


async def test_expired_speech_claim_can_be_recovered_once(db, core):
    mine = await upload(mentee)
    body = {"offering_id": QUESTION, "question_audio_file_id": mine["file_id"]}
    asked = await mentee("POST", "/v1/questions", body, 201)
    await db.execute(text("UPDATE question_threads SET transcript_tries=1, "
                          "transcript_lease_until=now()+interval '3 minutes'"))
    await db.commit()
    assert (await run_once())["transcripts"] == 0
    await db.execute(text("UPDATE question_threads SET transcript_lease_until=now()-interval '1 second'"))
    await db.commit()
    assert (await run_once())["transcripts"] == 1
    assert len(core.sent("/ai/audio/transcriptions")) == 1
    assert (await sara("GET", f"/v1/questions/{asked['id']}"))["transcript_status"] == "ready"


def session_body(days=60, **over):
    # 03:00 UTC is outside the sample mentors' hours, so no booking can be in the way
    start = (datetime.now(UTC) + timedelta(days=days)).replace(hour=3, minute=0, second=0)
    return {
        "topic": "ورود به بازار کار",
        "description": "پرسش و پاسخ دربارهٔ اولین شغل",
        "start_time_utc": start.isoformat(),
        "end_time_utc": (start + timedelta(hours=1)).isoformat(),
        "capacity": 2,
        "meeting_url": "https://meet.example.com/group",
        **over,
    }


async def test_group_session_seats(db):
    await mentee("POST", "/v1/office-hours", session_body(), 409)  # not a mentor
    made = await mentor("POST", "/v1/office-hours", session_body(), 201)
    await mentor("POST", "/v1/office-hours", session_body(), 409)  # same time
    path = f"/v1/office-hours/{made['id']}"
    public = await visitor("GET", path)
    assert public["remaining_seats"] == 2
    assert "meeting_url" not in public
    assert "questions" not in public

    people = [Api(f"usr_{n}") for n in range(5)]

    async def take(who):
        try:
            return await who("POST", path + "/register", {"question_text": "از کجا شروع کنم؟"}, 201)
        except AssertionError as exc:
            assert "409" in str(exc)
            return None

    got = [r for r in await asyncio.gather(*map(take, people)) if r]
    assert len(got) == 2
    assert got[0]["meeting_url"] == "https://meet.example.com/group"
    assert "user_id" not in str(got[0]["questions"])
    await stranger("GET", path + "/seat", expect=404)
    await stranger("POST", path + "/questions", {"question_text": "من ثبت‌نام نکرده‌ام"}, 403)
    queue = (await mentor("GET", path + "/seat"))["questions"]
    answered = {"is_answered": True}
    await sara("PATCH", f"{path}/questions/{queue[0]['id']}", answered, 404)
    shown = await mentor("PATCH", f"{path}/questions/{queue[0]['id']}", answered)
    assert shown["questions"][0]["is_answered"] is True
    await sara("POST", path + "/cancel", expect=404)


async def test_paid_seats_refunds_and_settlement(db):
    made = await mentor(
        "POST", "/v1/office-hours", session_body(price_per_seat_toman=100_000, capacity=5), 201
    )
    path = f"/v1/office-hours/{made['id']}"
    a, b = Api("usr_a"), Api("usr_b")
    for who in (a, b):
        waiting = await who("POST", path + "/register", {}, 201)
        assert waiting["seat_status"] == "awaiting_payment"
        assert waiting["meeting_url"] is None
    for seat in await rows(db, "SELECT id FROM office_hour_seats"):
        await pay(db, "office_hour_seats", str(seat["id"]), 100_000)
    assert (await a("GET", path + "/seat"))["seat_status"] == "registered"
    await a("DELETE", path + "/seat")
    [refund] = await staff("GET", "/v1/ops/refunds")
    assert refund["amount_toman"] == 100_000
    assert (await visitor("GET", path))["remaining_seats"] == 4
    await change(
        db,
        "UPDATE office_hours SET start_time_utc = now() - interval '3 days', "
        "end_time_utc = now() - interval '2 days'",
    )
    await run_once()
    await run_once()
    [payout] = await staff("GET", "/v1/ops/payouts")
    assert (payout["ref_type"], payout["net_amount_toman"]) == ("seat", 85_000)


async def test_a_cancelled_group_session_owes_everyone(db):
    made = await mentor("POST", "/v1/office-hours", session_body(price_per_seat_toman=50_000), 201)
    path = f"/v1/office-hours/{made['id']}"
    await mentee("POST", path + "/register", {}, 201)
    [seat] = await rows(db, "SELECT id FROM office_hour_seats")
    await pay(db, "office_hour_seats", str(seat["id"]), 50_000)
    await mentor("POST", path + "/cancel")
    assert len(await staff("GET", "/v1/ops/refunds")) == 1
    assert await visitor("GET", "/v1/office-hours") == []
