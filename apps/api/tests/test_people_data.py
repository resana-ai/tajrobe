"""Reports, blocks, and a person's right to a copy and to be forgotten."""

import json

import pytest
from conftest import (
    FREE,
    MARYAM,
    PAID,
    Api,
    book,
    core_says,
    mentee,
    mentor,
    pay,
    rows,
    shift,
    slots,
    staff,
    stranger,
    visitor,
)
from tajrobe_api.database import Base, async_session_factory
from tajrobe_api.events.relay import relay_once
from tajrobe_api.services.core_client import CoreError, get_core_client
from tajrobe_worker.main import run_once


async def everything(db) -> str:
    out = ""
    for table in Base.metadata.sorted_tables:
        out += str(await rows(db, f"SELECT * FROM {table.name}"))
    return out


async def deliver() -> None:
    while await relay_once(async_session_factory, Kafka(), get_core_client()):
        pass


async def test_reporting_blocks_both_ways(db):
    id_ = (await book(FREE))["booking_id"]
    report = {"booking_id": id_, "reason": "harassment", "details": "رفتار نامناسب داشت"}
    await mentor("POST", "/v1/reports", report, 201)
    own = (await mentor("GET", "/v1/mentors/me"))["id"]
    # A block by the mentor is indistinguishable from no block to a learner.
    assert await mentee("GET", f"/v1/blocks/{own}") == {"blocked_by_me": False}
    start = (await slots(minutes=15))[0]
    hold = {"offering_id": FREE, "start_time_utc": start}
    await mentee("POST", "/v1/holds", hold, 404)
    [seen] = await staff("GET", "/v1/ops/reports")
    assert (seen["reporter_id"], seen["reported_user_id"]) == (MARYAM, "usr_mentee")
    decision = {"notes": "گفت‌وگو شد", "suspend_mentor": True}
    await staff("POST", f"/v1/ops/reports/{seen['id']}/decide", decision, 409)
    decision["suspend_mentor"] = False
    await staff("POST", f"/v1/ops/reports/{seen['id']}/decide", decision)
    assert await staff("GET", "/v1/ops/reports") == []


async def test_only_the_person_who_blocked_can_see_or_clear_their_block(db):
    own = (await mentor("GET", "/v1/mentors/me"))["id"]
    path = f"/v1/blocks/{own}"
    await visitor("GET", path, expect=401)
    assert await mentee("GET", path) == {"blocked_by_me": False}
    report = {"mentor_id": own, "reason": "harassment", "details": "رفتار نامناسب داشت"}
    await mentee("POST", "/v1/reports", report, 201)
    assert await stranger("GET", path) == {"blocked_by_me": False}
    await stranger("DELETE", path, expect=204)
    assert await mentee("GET", path) == {"blocked_by_me": True}
    await mentee("DELETE", path, expect=204)
    assert await mentee("GET", path) == {"blocked_by_me": False}


async def test_export_has_mine_and_not_theirs(db):
    await book(FREE)
    mine = await mentee("GET", "/v1/me/export")
    assert mine["sessions"][0]["pre_session_goal"] == "آماده‌شدن برای مصاحبه"
    theirs = await mentor("GET", "/v1/me/export")
    assert theirs["mentor_profile"]["user_id"] == MARYAM
    assert "آماده‌شدن" not in json.dumps(theirs, ensure_ascii=False)
    assert "usr_mentee" not in json.dumps(theirs)


async def test_deleting_with_nothing_open(db):
    person = Api("usr_gone")
    id_ = (await book(FREE, who=person))["booking_id"]
    assert (await person("DELETE", "/v1/me"))["status"] == "erased"  # it cancels what is ahead
    await deliver()
    left = await everything(db)
    assert "usr_gone" not in left
    assert "آماده‌شدن" not in left
    assert (await mentor("GET", f"/v1/bookings/{id_}"))["status"] == "cancelled"


async def test_deleting_waits_for_money(db):
    person = Api("usr_gone")
    id_ = (await book(PAID, who=person))["booking_id"]
    await pay(db, "session_bookings", id_, 500_000)
    await core_says(
        "core.dsr.requested", dsr_id="dsr_1", kind="delete", subject={"user_id": "usr_gone"}
    )
    await run_once()
    assert "usr_gone" in await everything(db)
    [refund] = await staff("GET", "/v1/ops/refunds")
    await staff("POST", f"/v1/ops/refunds/{refund['id']}/sent", {"transfer_ref": "SATNA-9"})
    done = await run_once()
    assert done["deletions"] == 1, done
    await deliver()
    assert "usr_gone" not in await everything(db)


async def test_a_mentor_leaves(db):
    await core_says("core.user.deleted", user_id=MARYAM)
    await deliver()
    left = await everything(db)
    assert MARYAM not in left
    assert "usr_reza_tehran_02" in left


async def test_core_data_requests(db, core):
    await book(FREE)
    subject = {"user_id": "usr_mentee", "emails": [], "phones": []}
    await core_says("core.dsr.requested", dsr_id="dsr_2", kind="access", subject=subject)
    [result] = core.sent("/dsr/dsr_2/result")
    assert result["export_file_id"].startswith("file_")
    assert result["summary"]["sessions"] == 1
    await core_says(
        "core.dsr.requested", dsr_id="dsr_3", kind="access", subject={"emails": ["x@y.z"]}
    )
    assert core.sent("/dsr/dsr_3/result")


async def test_attachments_go_after_a_week(db, core):
    uploaded = await mentee(
        "POST", "/v1/files", expect=201, files={"file": ("cv.pdf", b"%PDF", "application/pdf")}
    )
    start = (await slots(minutes=15))[-1]
    hold = await mentee("POST", "/v1/holds", {"offering_id": FREE, "start_time_utc": start}, 201)
    body = {
        "hold_id": hold["hold_id"],
        "pre_session_goal": "بازبینی رزومهٔ من",
        "attachment_file_ids": [uploaded["file_id"]],
    }
    id_ = (await mentee("POST", "/v1/bookings", body, 201))["booking_id"]
    path = f"/v1/bookings/{id_}/files/{uploaded['file_id']}"
    assert (await mentor("GET", path))["url"].startswith("https://files.")
    await shift(db, id_, days=8)
    await run_once()
    await run_once()
    assert ("DELETE", f"/files/{uploaded['file_id']}", None) in core.calls
    await mentor("GET", path, expect=404)


class Kafka:
    def __init__(self) -> None:
        self.sent = []

    async def send_and_wait(self, topic, value, key, headers):
        self.sent.append((topic, json.loads(value)))


async def test_events_and_notices_leave_once(db, core):
    await book(FREE)
    kafka = Kafka()
    core.down = True
    await relay_once(async_session_factory, kafka, get_core_client())
    core.down = False
    await relay_once(async_session_factory, kafka, get_core_client())
    await relay_once(async_session_factory, kafka, get_core_client())
    assert [t for t, _ in kafka.sent] == ["tajrobe.session"]
    assert kafka.sent[0][1]["type"] == "tajrobe.session.booked"
    notices = core.sent("/notifications")
    assert notices
    assert all(set(n["title"]) == {"fa", "en"} for n in notices)


@pytest.mark.parametrize("kind", ["access", "delete"])
async def test_privacy_address_checked_before_reading_or_removing_data(db, core, kind):
    mine = (await book(FREE))["booking_id"]
    before = list(core.calls)
    base = {"kind": kind, "subject": {"user_id": "usr_mentee"}, "products": ["tajrobe"]}
    for value in [None, True, False, 123, "", " ", "../other", "a/b", {"x": "y"}]:
        bad = {**base, "dsr_id": value}
        with pytest.raises(CoreError, match="dsr_id"):
            await core_says("core.dsr.requested", **bad)
    bad = base
    with pytest.raises(CoreError, match="dsr_id"):
        await core_says("core.dsr.requested", **bad)
    for address in [[], ["tik"], None, "tajrobe", ["tajrobe", False]]:
        bad = {**base, "dsr_id": "dsrr_1", "products": address}
        await core_says("core.dsr.requested", **bad)
    assert core.calls == before
    assert (await mentee("GET", f"/v1/bookings/{mine}"))["status"] == "confirmed"


async def test_account_deletion_requires_a_real_user_id(db, core):
    person = Api("True")
    mine = (await book(FREE, who=person))["booking_id"]
    before = list(core.calls)
    for value in (None, True, False, 99, "", "x/y", ["other"]):
        with pytest.raises(CoreError, match="user_id"):
            await core_says("core.user.deleted", user_id=value)
    assert core.calls == before
    assert (await person("GET", f"/v1/bookings/{mine}"))["status"] == "confirmed"
