"""Every tool of the manifest is called once with valid values, against the real routes and the real database.

A tool that names a route that does not exist, or sends it a value it does not take, fails here.
"""

import json

from conftest import (
    FREE,
    MARYAM,
    PAID,
    QUESTION,
    SARA,
    STAFF_SCOPES,
    mentee,
    mentor,
    pay,
    shift,
    slots,
    staff,
)
from sqlalchemy import text
from tajrobe_worker.main import run_once
from test_agent_actions import AGENT
from test_mcp import GOAL, MANIFEST, call, gateway, starts
from test_questions_and_groups import session_body

TOOLS = MANIFEST["tools"]
MARYAM_ID = PAID[:-1] + "1"
B = "/v1/bookings/"
REF = ", 'ref_id', gen_random_uuid()"
COPIES = 205  # more than one page of a route, which are 20 to 200 rows long
COPY = """
INSERT INTO {table} SELECT (jsonb_populate_record(CAST(NULL AS {table}),
    to_jsonb(r) || CAST(:over AS jsonb) || jsonb_build_object('id', gen_random_uuid(){unique}))).*
FROM (SELECT * FROM {table} WHERE {which} LIMIT 1) r, generate_series(1, :copies) AS n
"""


async def test_every_tool_of_the_manifest_works_with_valid_values(db, core):
    core.policy = "allow"  # what Core answers once the person said yes
    called: set[str] = set()
    async with gateway() as rpc:

        async def use(name, _given=None, who="usr_mentee", scope=None, **given):
            claims = AGENT | ({"scope": scope} if scope else {})
            answer = await call(rpc, name, {**(_given or {}), **given}, who=who, **claims)
            assert isinstance(answer, dict), f"{name}: {answer}"
            assert answer.get("status") != "pending_approval", (name, answer)
            if TOOLS[name] == "critical":  # the page and nothing else
                assert answer["status"] == "needs_person", (name, answer)
            called.add(name)
            return answer

        async def book(offering=FREE):
            times = await use("get_mentor_slots", offering_id=offering)
            made = await use(
                "book_session",
                offering_id=offering,
                start=starts(times)[-1],
                goal=GOAL,
            )
            return {"session_id": made["session_id"]}

        # finding a mentor
        one = {"mentor_id": MARYAM_ID}
        await use("find_mentors", max_price_toman=600_000)
        await use("match_mentors", role_or_goal="معمار نرم‌افزار", max_budget_toman=600_000)
        for name in ("get_mentor", "get_mentor_reviews", "is_waiting_for_mentor"):
            await use(name, one)
        await use("search_records", q="معمار")

        # moving and leaving sessions
        session = await book()
        await use("list_my_sessions")
        await use("get_session", session)
        notes, core.answer = core.answer, '{"questions": ["از کجا شروع کنم؟"]}'
        await use("suggest_session_questions", session)
        core.answer = notes
        await use(
            "prepare_session", session, situation="دو مصاحبه در پیش دارم", questions=["از کجا؟"]
        )
        free = (await slots(minutes=15))[:2]
        await use("propose_session_times", session, who=MARYAM, start_times_utc=free)
        await use("accept_session_time", session, selected_slot_index=0)
        await shift(db, session["session_id"], minutes=5)
        await use("report_connection_problem", session, new_start_utc=(await slots(minutes=15))[5])
        await use("cancel_session", session, reason="برنامه‌ام تغییر کرد")
        session = await book()
        free = (await slots(minutes=15))[:1]
        await use("propose_session_times", session, who=MARYAM, start_times_utc=free)
        await use("decline_session_times", session, reason="آن روز در سفر هستم.")

        # one session to its end
        session = await book(PAID)
        id_ = session["session_id"]
        assert await pay(db, "session_bookings", id_, 500_000)
        link = "https://meet.example.com/room"
        await use("set_session_meeting_link", session, who=MARYAM, meeting_url=link)
        await use("join_session", session)
        await use("report_no_show", session)
        await shift(db, id_, minutes=30)
        await mentee("POST", B + id_ + "/join")
        await mentor("POST", B + id_ + "/join")
        await use("get_session_attendance", session)
        await use("complete_session", session)
        await mentee("POST", B + id_ + "/complete")
        raw = "رزومه طولانی است و باید کوتاه شود"
        await use("draft_session_notes", session, who=MARYAM, raw_notes=raw)
        task = {"id": "a", "title": "رزومه را کوتاه کن"}
        await use("save_session_notes", session, who=MARYAM, mentor_notes=raw, action_items=[task])
        await use("get_session_notes", session)
        # its argument has the name the route's body gives it
        await use("check_session_task", session, item_id="a", completed=True)
        await use("review_session", session, rating=5, review_text="بسیار مفید بود")
        await use("get_session_review", session)
        await use("open_session_dispute", session, reason="quality", details="زود رفت و آماده نبود")
        await use("list_session_disputes", session)

        # short questions
        for answered in (True, False):
            asked = await use("ask_question", offering_id=QUESTION, question="از کجا شروع کنم؟")
            thread = {"question_id": asked["question_id"]}
            if answered:
                await use("answer_question", thread, who=SARA, answer_text="سه پروژه کافی است.")
            else:
                await use("decline_question", thread, who=SARA, reason="در تخصص من نیست")
        await use("get_question", thread)
        await use("list_my_questions")

        # group sessions
        made = await use("create_group_session", session_body(), who=MARYAM)
        group = {"group_session_id": made["result"]["id"]}
        await use("list_group_sessions")
        await use("get_group_session", group)
        await use("join_group_session", group, question_text="از کجا شروع کنم؟")
        await use("ask_group_question", group, question_text="رزومه چند صفحه باشد؟")
        seat = await use("get_my_group_seat", group)
        await use(
            "mark_group_question_answered",
            group,
            who=MARYAM,
            question_id=seat["result"]["questions"][0]["id"],
            is_answered=True,
        )
        await use("leave_group_session", group)
        await use("cancel_group_session", group, who=MARYAM)

        # a paid session nobody objects to, so that there is something to pay out
        kept = (await book(PAID))["session_id"]
        assert await pay(db, "session_bookings", kept, 500_000)
        await shift(db, kept, minutes=30)
        await mentee("POST", B + kept + "/join")
        await mentor("POST", B + kept + "/join")
        await mentee("POST", B + kept + "/complete")
        window_over = "UPDATE session_bookings SET dispute_deadline_at = now() WHERE id = :id"
        await db.execute(text(window_over), {"id": kept})
        await db.commit()
        await run_once()

        # and a paid one the mentor calls off, so that there is something to give back
        lost = (await book(PAID))["session_id"]
        assert await pay(db, "session_bookings", lost, 500_000)
        await use("cancel_session", session_id=lost, who=MARYAM, reason="بیمار شدم")

        # working as a mentor
        profile = {
            "display_name": "نیما فلاح",
            "headline": "مدیر محصول",
            "bio": "ده سال مدیر محصول بوده‌ام",
            "industry": "نرم‌افزار",
        }
        await use("become_mentor", profile, who="usr_new")
        await use("update_mentor_profile", who=MARYAM, headline="معمار سیستم‌های بزرگ")
        await use("get_my_mentor_profile", who=MARYAM)
        await use("get_my_mentor_hours", who=MARYAM)
        offering = await use(
            "create_offering",
            who=MARYAM,
            title="مرور رزومه",
            description="رزومه را با هم می‌خوانیم",
            price_toman=300_000,
        )
        own = {"offering_id": offering["result"]["id"]}
        await use("update_offering", own, who=MARYAM, price_toman=350_000)
        await use("archive_offering", own, who=MARYAM)
        await use("list_my_earnings", who=MARYAM)
        await use("set_mentor_hours", who=MARYAM, rules=[], exceptions=[])
        await use("wait_for_mentor", one)  # a mentor with no open time has a waiting list
        await use("stop_waiting_for_mentor", one)

        # staff, whose lists have something in them
        await use("report_person", session, reason="harassment", details="رفتار نامناسب داشت")
        await run_once()
        for name in ("disputes", "reports", "payouts", "refunds"):
            await use(f"list_staff_{name}", who="usr_staff", scope=STAFF_SCOPES)
        [dispute] = await staff("GET", "/v1/ops/disputes")
        [report] = await staff("GET", "/v1/ops/reports")
        decision = {"who": "usr_staff", "scope": STAFF_SCOPES, "notes": "با هر دو صحبت شد"}
        await use("decide_dispute", item_id=dispute["id"], refund_percent=40, **decision)
        await use("decide_report", item_id=report["id"], suspend_mentor=False, **decision)
        sent = {"kind": "refunds", "item_id": dispute["id"], "transfer_ref": "SATNA-7"}
        await use("record_transfer", sent, who="usr_staff", scope=STAFF_SCOPES)
        assert len(await staff("GET", "/v1/ops/disputes")) == 1  # none of the three decided

        # no list ends in silence: each says how many there are, and its last row can be reached
        code = ", 'booking_code', left(replace(CAST(gen_random_uuid() AS text), '-', ''), 16)"
        session_of = (
            ", 'booking_id', (SELECT id FROM session_bookings b WHERE NOT EXISTS "
            "(SELECT 1 FROM reviews v WHERE v.booking_id = b.id) ORDER BY b.id OFFSET n LIMIT 1)"
        )
        long = [
            ("list_my_sessions", {}, "session_bookings", "true", {"payment_id": None}, code),
            ("get_mentor_reviews", one, "reviews", "true", {}, session_of),
            ("list_session_disputes", session, "dispute_records", "true", {}, ""),
            ("list_staff_disputes", {}, "dispute_records", "status = 'pending_review'", {}, ""),
            ("list_staff_reports", {}, "safety_reports", "status = 'open'", {}, ""),
            ("list_staff_payouts", {}, "payout_records", "true", {"status": "pending"}, REF),
            ("list_my_earnings", {}, "payout_records", "true", {}, REF),
            ("list_staff_refunds", {}, "refund_records", "true", {"status": "pending"}, ""),
            ("list_my_questions", {}, "question_threads", "true", {"payment_id": None}, ""),
            ("list_group_sessions", {}, "office_hours", "true", {"status": "scheduled"}, ""),
            ("find_mentors", {}, "mentor_profiles", "true", {}, ", 'user_id', gen_random_uuid()"),
        ]
        for name, given, table, which, over, unique in long:
            statement = COPY.format(table=table, which=which, unique=unique)
            await db.execute(text(statement), {"over": json.dumps(over), "copies": COPIES})
            await db.commit()
            who = {"who": "usr_staff", "scope": STAFF_SCOPES} if "staff" in name else {}
            if name == "list_my_earnings":
                who = {"who": MARYAM}
            first = await use(name, given, **who)
            total = first["total"]
            assert total >= COPIES, name
            assert first["shown"].endswith(f" of {total}"), name
            assert "call again with skip=" in first["more"], name
            last = await use(name, given, skip=total - 1, **who)
            assert (last["shown"], "more" in last) == (f"1 of {total}", False), name

        await use("unblock_mentor", one)
        await use("get_my_account")
        await use("export_my_data")
        await use("delete_my_data")
    left = await db.scalar(text("SELECT count(*) FROM session_bookings"))
    assert left == 5 + COPIES
    assert called == set(TOOLS)
