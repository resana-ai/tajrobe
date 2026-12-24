"""Check private history search against PostgreSQL, API scopes and mentor payment rules."""

from conftest import MARYAM, PAID, QUESTION, SARA, Api, book, mentee, mentor, pay, stranger
from tajrobe_api.services.record_search import search

questions = "/v1/questions/search"
bookings = "/v1/bookings/search"


async def test_words_before_pagination_and_spelling(db):
    async def ask(topic):
        return await mentee(
            "POST", "/v1/questions", {"offering_id": QUESTION, "question_text": topic}, 201
        )

    first = await ask("بررسی یک پروژه")
    newer = await ask("پروژه  یک تازه")
    await ask("درباره نگارش رزومه")
    body = {"query": "يك پروژه", "limit": 1}
    page = await mentee("POST", questions, body)
    assert page["total"] == 2
    assert [item["id"] for item in page["items"]] == [newer["id"]]
    last = await mentee("POST", questions, {**body, "offset": 1})
    assert last["items"][0]["id"] == first["id"]
    assert "question_text" not in last["items"][0]
    assert (await stranger("POST", questions, body))["total"] == 0
    assert (await mentee("POST", questions, {**body, "role": "mentor"}))["total"] == 0
    assert (await Api(SARA)("POST", questions, {**body, "role": "mentor"}))["total"] == 2
    for invalid in (
        {"query": " "},
        {"query": "%"},
        {"offset": -1},
        {"limit": 26},
        {"role": "staff"},
    ):
        await mentee("POST", questions, {**body, **invalid}, expect=422)


async def test_booking_code_keeps_unpaid_sessions_private(db):
    reservation = await book(PAID)
    detail = await mentee("GET", "/v1/bookings/" + reservation["booking_id"])
    body = {"query": detail["booking_code"]}
    exact = detail["booking_code"].lower()
    personal = await search(db, "usr_mentee", exact, 5, frozenset({"session"}))
    assert personal["exact_session_id"] == detail["id"]
    assert detail["booking_code"] not in str(personal)
    for user, query in (("usr_stranger", exact), (MARYAM, exact), ("usr_mentee", exact[:-1])):
        assert "exact_session_id" not in await search(db, user, query, 5, frozenset({"session"}))
    assert (await mentee("POST", bookings, body))["items"][0]["id"] == detail["id"]
    assert (await stranger("POST", bookings, body))["total"] == 0
    body["role"] = "mentor"
    assert (await mentor("POST", bookings, body))["total"] == 0
    term = detail["offering_title"]
    assert not (await search(db, MARYAM, term, 5, frozenset({"session"})))["items"]
    assert await pay(db, "session_bookings", detail["id"], 500_000)
    confirmed = await search(db, MARYAM, exact, 5, frozenset({"session"}))
    assert confirmed["exact_session_id"] == detail["id"]
    assert (await mentor("POST", bookings, body))["total"] == 1
    assert (await search(db, MARYAM, term, 5, frozenset({"session"})))["total"] == 1


async def test_spoken_questions_and_answers_have_private_hits_without_snippets(db):
    from conftest import rows
    from tajrobe_worker.main import run_once

    voice = await mentee("POST", "/v1/files", expect=201, files={"file": ("voice.webm", b"audio", "audio/webm")})
    body = {"offering_id": QUESTION, "question_audio_file_id": voice["file_id"]}
    thread = await mentee("POST", "/v1/questions", body, 201)
    assert (await run_once())["transcripts"] == 1
    await Api(SARA)("POST", "/v1/questions/" + thread["id"] + "/answer", {"answer_text": "نمونه کاری دقیق بنویسید"})
    [owner] = await rows(db, "SELECT mentee_id FROM question_threads")
    for query in ("متن پرسش", "نمونه كاري"):
        result = await mentee("POST", questions, {"query": query})
        assert result["items"][0]["id"] == thread["id"]
        assert (await mentee("POST", questions, {"query": query, "role": "mentor"}))["total"] == 0
        assert (await stranger("POST", questions, {"query": query}))["total"] == 0
        reply = await search(db, owner["mentee_id"], query, 5, frozenset({"question"}))
        assert reply["items"][0]["id"] == thread["id"]
        for private in ("متن پرسش", "نمونه کاری"):
            assert private not in str(result) and private not in str(reply)
