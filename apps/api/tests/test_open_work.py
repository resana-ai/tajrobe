"""One refusal, one broken row or an outage holds up nobody else, and nothing is lost. Every call to Core goes through
the real client, so its refusals arrive as they do in production.
"""

import json
import logging
import uuid

import pytest
from aiokafka.errors import KafkaTimeoutError, MessageSizeTooLargeError
from conftest import FREE, ORG, PAID, Api, book, mentee, rows, visitor
from sqlalchemy import text
from tajrobe_api.database import async_session_factory as factory
from tajrobe_api.events.consumer import handle
from tajrobe_api.events.open_work import receive, retry_next
from tajrobe_api.events.relay import relay_once
from tajrobe_api.services.core_client import get_core_client
from tajrobe_api.services.ledger_service import LedgerService
from tajrobe_worker.main import run_once


class Broken:
    """Kafka that fails for one record only."""

    def __init__(self, key, error):
        self.key, self.error, self.sent = key, error, []

    async def send_and_wait(self, topic, value, key, headers):
        if key.decode() == self.key and self.error:
            raise self.error
        self.sent.append((key.decode(), json.loads(value)["type"]))


def said(type_, **data):
    event = {"specversion": "1.0", "id": uuid.uuid4().hex, "type": type_, "source": "core"}
    return json.dumps(event | {"subject": "x", "data": data}).encode()


async def due_now(db):
    await db.execute(text("UPDATE open_work SET next_try_at = now()"))
    await db.execute(text("UPDATE outbox_events SET retry_at = now() WHERE retry_at IS NOT NULL"))
    await db.commit()


async def upload(who):
    files = {"file": ("cv.pdf", b"%PDF", "application/pdf")}
    return (await who("POST", "/v1/files", expect=201, files=files))["file_id"]


async def test_a_refused_notice_is_set_aside_and_an_outage_loses_none(db, core):
    await book(FREE)
    waiting = await rows(db, "SELECT * FROM outbox_events WHERE aggregate_type = 'user'")
    assert waiting
    core.down = True
    for _ in range(30):  # longer than the twenty tries after which a notice used to be dropped
        await due_now(db)
        await relay_once(factory, None, get_core_client())
    assert len(await rows(db, "SELECT * FROM outbox_events WHERE aggregate_type = 'user'")) == len(
        waiting
    )
    core.down = False
    core.refuse["/notifications"] = 403
    await due_now(db)
    await relay_once(factory, None, get_core_client())
    kept = await rows(db, "SELECT * FROM outbox_events WHERE aggregate_type = 'user'")
    assert len(kept) == len(waiting)
    assert all(r["refused_at"] and "403" in r["error"] for r in kept)
    core.refuse.clear()
    await book(FREE)
    kafka = Broken("", None)
    await relay_once(factory, kafka, get_core_client())
    assert len(kafka.sent) == 2
    assert len(await rows(db, "SELECT id FROM outbox_events")) == len(waiting)
    page = await visitor("GET", "/metrics")
    assert f'tajrobe_outbox_events{{state="refused"}} {len(waiting)}' in page.text


@pytest.mark.parametrize("error", [MessageSizeTooLargeError(), KafkaTimeoutError()])
async def test_one_broken_event_holds_only_its_own_record(db, core, error):
    first = (await book(FREE))["booking_id"]
    await mentee("POST", f"/v1/bookings/{first}/cancel", {"reason": "برنامه عوض شد"})
    second = (await book(FREE))["booking_id"]
    kafka = Broken(first, error)
    for _ in range(3):
        await relay_once(factory, kafka, get_core_client())
    assert [key for key, _ in kafka.sent] == [second]
    kafka.error = None
    await due_now(db)
    await relay_once(factory, kafka, get_core_client())
    later = [type_ for key, type_ in kafka.sent if key == first]
    if isinstance(error, KafkaTimeoutError):
        assert later == ["tajrobe.session.booked", "tajrobe.session.cancelled"]
    else:
        assert later == []  # both never fit, and both are kept
        assert len(await rows(db, "SELECT id FROM outbox_events WHERE refused_at IS NOT NULL")) == 2


@pytest.mark.parametrize("status", [403, 422, 503])
async def test_a_deletion_stays_open_with_an_alarm_and_others_go_on(db, core, caplog, status):
    gone, other = Api("usr_gone"), Api("usr_other")
    file_id, theirs = await upload(gone), await upload(other)
    core.refuse[f"/files/{file_id}"] = status
    with caplog.at_level(logging.ERROR):
        await receive(factory, handle, said("core.user.deleted", user_id="usr_gone"))
    assert "core.user.deleted" in caplog.text
    await receive(factory, handle, said("core.user.deleted", user_id="usr_other"))
    assert [r["file_id"] for r in await rows(db, "SELECT file_id FROM uploads")] == [file_id]
    assert ("DELETE", f"/files/{theirs}", None) in core.calls
    await db.execute(text("UPDATE open_work SET created_at = now() - interval '10 minutes'"))
    await due_now(db)
    page = (await visitor("GET", "/metrics")).text
    assert 'tajrobe_open_work{kind="deletion",state="waiting"} 1' in page
    assert int(page.split("\ntajrobe_oldest_waiting_seconds ")[1].split()[0]) >= 600
    caplog.clear()
    assert await retry_next(factory, handle) is True
    assert "still open" in caplog.text
    [row] = await rows(db, "SELECT * FROM open_work")
    assert row["refused_at"] is None and str(status) in row["error"]
    core.refuse.clear()
    await due_now(db)
    assert (await run_once())["open work"] == 1
    assert (
        await rows(db, "SELECT * FROM uploads") == await rows(db, "SELECT * FROM open_work") == []
    )


async def test_a_refused_answer_does_not_bring_the_persons_data_back(db, core):
    person = Api("usr_gone")
    await upload(person)
    core.refuse["/dsr/"] = 404
    asked = {"dsr_id": "dsr_1", "kind": "delete", "subject": {"user_id": "usr_gone"}}
    await receive(factory, handle, said("core.dsr.requested", **asked))
    assert await rows(db, "SELECT * FROM uploads") == []
    [row] = await rows(db, "SELECT * FROM open_work")
    assert (row["kind"], row["refused_at"]) == ("result", None)
    page = (await visitor("GET", "/metrics")).text
    assert 'tajrobe_open_work{kind="privacy",state="waiting"} 1' in page
    core.refuse.clear()
    await due_now(db)
    await retry_next(factory, handle)
    assert core.sent("/dsr/dsr_1/result")[-1]["summary"] == {"erased": True}
    assert await rows(db, "SELECT * FROM open_work") == []


async def test_a_waiting_deletion_that_fails_does_not_stop_the_next(db, core):
    files = {name: await upload(Api(name)) for name in ("usr_a", "usr_b")}
    for name in files:
        await db.execute(
            text("INSERT INTO deletion_requests (user_id, requested_at) VALUES (:u, now())"),
            {"u": name},
        )
    await db.commit()
    core.refuse[f"/files/{files['usr_a']}"] = 403
    assert (await run_once())["deletions"] == 1
    assert [r["user_id"] for r in await rows(db, "SELECT user_id FROM deletion_requests")] == [
        "usr_a"
    ]
    page = (await visitor("GET", "/metrics")).text
    assert 'tajrobe_open_work{kind="deletion",state="waiting"} 1' in page
    assert [r["user_id"] for r in await rows(db, "SELECT user_id FROM uploads")] == ["usr_a"]


async def test_a_payment_that_cannot_be_booked_is_kept_and_counts_once(db, core, monkeypatch):
    id_ = (await book(PAID))["booking_id"]
    [row] = await rows(db, "SELECT payment_id FROM session_bookings")
    paid = {"payment_id": row["payment_id"], "org_id": ORG, "product": "tajrobe"}
    paid |= {"item": "tajrobe.booking", "amount_irr": 5_000_000}

    async def broken(*_, **__):
        raise RuntimeError

    with monkeypatch.context() as patch:
        patch.setattr(LedgerService, "record_charge_and_hold", broken)
        await receive(factory, handle, said("core.invoice.paid", **paid))
    assert (await mentee("GET", f"/v1/bookings/{id_}"))["status"] == "awaiting_payment"
    [row] = await rows(db, "SELECT kind, refused_at, error FROM open_work")
    assert row == {"kind": "event", "refused_at": None, "error": "RuntimeError"}
    page = (await visitor("GET", "/metrics")).text
    assert 'tajrobe_open_work{kind="payment",state="waiting"} 1' in page
    await due_now(db)
    await retry_next(factory, handle)
    assert (await mentee("GET", f"/v1/bookings/{id_}"))["status"] == "confirmed"
    assert await rows(db, "SELECT * FROM open_work") == []
