"""The migrations build exactly what the models describe, and later ones keep existing rows."""

import json
import uuid

import pytest
import pytest_asyncio
from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from anyio import to_thread
from conftest import FREE, Api, book, rows
from sqlalchemy import text
from tajrobe_api.database import Base, engine
from tajrobe_api.database import async_session_factory as factory
from tajrobe_api.events.consumer import handle
from tajrobe_api.events.open_work import receive, retry_next
from tajrobe_api.events.relay import relay_once
from tajrobe_api.services.core_client import get_core_client
from tajrobe_worker.main import run_once


async def test_no_drift(schema):
    def diff(conn):
        context = MigrationContext.configure(conn, opts={"compare_type": True})
        return compare_metadata(context, Base.metadata)

    async with engine.connect() as conn:
        assert await conn.run_sync(diff) == []


async def test_rows_survive_later_versions(schema):
    """In a schema of its own: the first version, one row of each changed kind, then the later ones."""
    from alembic.operations import Operations
    from alembic.script import ScriptDirectory

    config = Config("apps/api/alembic.ini")
    config.set_main_option("script_location", "apps/api/migrations")
    scripts = ScriptDirectory.from_config(config)
    name = f"old_{uuid.uuid4().hex[:8]}"

    def run(conn, revision):
        with Operations.context(MigrationContext.configure(conn)):
            scripts.get_revision(revision).module.upgrade()

    async with engine.connect() as conn:
        transaction = await conn.begin()
        await conn.execute(text(f"CREATE SCHEMA {name}"))
        await conn.execute(text(f"SET LOCAL search_path TO {name}"))
        await conn.run_sync(run, "0001")
        ids = {k: str(uuid.uuid4()) for k in ("mentor", "offering", "booking", "group", "x")}
        for sql in OLD_ROWS:
            await conn.execute(text(sql), {k: v for k, v in ids.items() if f":{k}" in sql})
        await conn.run_sync(run, "0002")
        booking = (await conn.execute(text("SELECT * FROM session_bookings"))).mappings().one()
        assert booking["meeting_url"] == "https://meet.example.com/a"
        assert booking["intake_answers"] == []
        dispute = (await conn.execute(text("SELECT * FROM dispute_records"))).mappings().one()
        assert (dispute["initiator_id"], dispute["status"]) == ("usr_1", "pending_review")
        payout = (await conn.execute(text("SELECT * FROM payout_records"))).mappings().one()
        assert (payout["ref_type"], str(payout["ref_id"])) == ("booking", ids["booking"])
        seats = await conn.scalars(text("SELECT user_id FROM office_hour_seats ORDER BY 1"))
        assert list(seats) == ["usr_1", "usr_2"]
        await conn.run_sync(run, "0003")
        booking = (await conn.execute(text("SELECT * FROM session_bookings"))).mappings().one()
        assert (booking["reminders_sent"], booking["preparation"]) == ([], {})
        await conn.run_sync(run, "0004")
        assert (await conn.scalar(text("SELECT count(*) FROM agent_calls"))) == 0
        await conn.run_sync(run, "0005")
        assert (await conn.scalar(text("SELECT count(*) FROM open_work"))) == 0
        await conn.execute(
            text("UPDATE mentor_profiles SET headline = 'معمار سيستم', skills = '[\"Go\"]'")
        )
        await conn.run_sync(run, "0006")
        mentor = (await conn.execute(text("SELECT * FROM mentor_profiles"))).mappings().one()
        assert mentor["skill_words"] == ["go"]
        assert {"architect", "معمار", "سیستم", "go"} <= set(mentor["search_words"])
        await transaction.rollback()
    # its connection remembers these tables' older columns; the next test needs a fresh one
    await engine.dispose()


OLD_ROWS = [
    """INSERT INTO mentor_profiles (id, user_id, display_name, headline, bio, industry, skills) VALUES (:mentor, 'usr_m', 'n', 'h', 'b', 'i', '[]')""",
    """INSERT INTO offerings (id, mentor_id, title, description, intake_questions)
       VALUES (:offering, :mentor, 't', 'd', '[]')""",
    """INSERT INTO session_bookings (id, booking_code, offering_id, mentor_id, mentee_id,
       start_time_utc, end_time_utc, price_toman_snapshotted, cancellation_policy,
       meeting_url_primary, meeting_url_fallback, pre_session_goal, pre_session_files)
       VALUES (:booking, 'TB-1', :offering, :mentor, 'usr_1', now(), now(), 1, '{}',
       'https://meet.example.com/a', 'https://meet.example.com/b', 'g', '[]')""",
    """INSERT INTO disputes (id, booking_id, reporter_user_id, reason_code, statement)
       VALUES (:x, :booking, 'usr_1', 'late', 's')""",
    """INSERT INTO payout_records (id, mentor_id, booking_id, gross_amount_toman,
       commission_amount_toman, net_amount_toman, sheba_number)
       VALUES (:x, :mentor, :booking, 1, 0, 1, 'IR1')""",
    """INSERT INTO office_hours (id, mentor_id, topic, description, start_time_utc, end_time_utc,
       meeting_url_primary, meeting_url_fallback, question_queue, registered_mentee_ids)
       VALUES (:group, :mentor, 't', 'd', now(), now(), 'https://a', 'https://b', '[]',
       '["usr_1", "usr_2", "usr_1"]')""",
]


# tables that version 0003 does not have
LATER = ("open_work", "agent_calls", "favourite_mentors")


class Kafka:
    def __init__(self):
        self.sent = []

    async def send_and_wait(self, topic, value, key, headers):
        self.sent.append(json.loads(value)["id"])


async def go(direction, revision):
    config = Config("apps/api/alembic.ini")
    config.set_main_option("script_location", "apps/api/migrations")
    await engine.dispose()
    await to_thread.run_sync(direction, config, revision)


async def content():
    """Every row of every table that all these versions have."""
    names = [n for n in Base.metadata.tables if n not in LATER]
    async with factory() as session:
        return {
            n: list(await session.scalars(text(f"SELECT to_jsonb(t) FROM {n} t"))) for n in names
        }


def common(found, like):
    """The rows with only the columns the other version has too."""
    return {
        name: sorted(
            json.dumps(
                {k: v for k, v in row.items() if not like[name] or k in like[name][0]},
                sort_keys=True,
            )
            for row in some
        )
        for name, some in found.items()
    }


@pytest_asyncio.fixture
async def back_to_head(db):
    yield
    async with factory() as session, session.begin():
        if await session.scalar(text("SELECT to_regclass('open_work')")):
            await session.execute(text("TRUNCATE open_work, outbox_events"))
    await go(command.upgrade, "head")
    await engine.dispose()


async def test_a_database_in_use_goes_down_and_up_and_what_waits_leaves_once(
    db, core, back_to_head
):
    await book(FREE)
    sent_before = Kafka()
    await relay_once(factory, sent_before, get_core_client())
    assert sent_before.sent
    await Api("usr_gone")(
        "POST", "/v1/files", expect=201, files={"file": ("cv.pdf", b"%PDF", "application/pdf")}
    )
    await db.execute(
        text("INSERT INTO deletion_requests (user_id, requested_at) VALUES ('usr_gone', now())")
    )
    await db.commit()
    await book(FREE)
    before = await content()
    for revision in ("0004", "0003"):
        await go(command.downgrade, revision)
        now = await content()
        assert common(now, before) == common(before, now)
    for revision in ("0004", "head"):
        await go(command.upgrade, revision)
        now = await content()
        assert common(now, before) == common(before, now)
    waiting = now["outbox_events"]
    events = [r["payload"]["id"] for r in waiting if r["aggregate_type"] != "user"]
    notices = [r["aggregate_id"] for r in waiting if r["aggregate_type"] == "user"]
    assert events
    assert notices
    kafka = Kafka()
    already = len(core.sent("/notifications"))
    for _ in range(3):
        await relay_once(factory, kafka, get_core_client())
    assert sorted(kafka.sent) == sorted(events)
    assert not set(kafka.sent) & set(sent_before.sent)
    told = [n["user_ids"][0] for n in core.sent("/notifications")[already:]]
    assert sorted(told) == sorted(notices)
    assert (await run_once())["deletions"] == 1
    assert await rows(db, "SELECT * FROM uploads WHERE user_id = 'usr_gone'") == []


async def test_going_down_stops_while_a_deletion_is_open(db, core, back_to_head):
    core.refuse["/dsr/"] = 503
    asked = {"dsr_id": "dsr_1", "kind": "delete", "subject": {"user_id": "usr_gone"}}
    event = {"specversion": "1.0", "id": uuid.uuid4().hex, "source": "core", "subject": "x"}
    event |= {"type": "core.dsr.requested", "data": asked}
    await receive(factory, handle, json.dumps(event).encode())
    with pytest.raises(RuntimeError, match="open rows"):
        await go(command.downgrade, "0004")
    assert await rows(db, "SELECT version_num FROM alembic_version") == [{"version_num": "0008"}]
    core.refuse.clear()
    await rows(db, "UPDATE open_work SET next_try_at = now() RETURNING id")
    await retry_next(factory, handle)
    assert await rows(db, "SELECT id FROM open_work") == []
    await go(command.downgrade, "0004")
