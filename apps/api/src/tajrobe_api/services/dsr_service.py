"""A person's own data: give them a copy, or erase it once nothing of theirs is still open."""

import json
import logging
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import and_, delete, inspect, or_, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.database import Base
from tajrobe_api.events import open_work
from tajrobe_api.events.outbox import NOTICE, OutboxEvent
from tajrobe_api.models import (
    AgentCall,
    AttendanceRecord,
    AvailabilityException,
    AvailabilityRule,
    DeletionRequest,
    DisputeRecord,
    FavouriteMentor,
    MentorProfile,
    Offering,
    OfficeHour,
    OfficeHourSeat,
    PayoutRecord,
    QuestionThread,
    RefundRecord,
    Review,
    SafetyReport,
    SessionBooking,
    SessionNote,
    SlotHold,
    Upload,
    UserBlock,
    WaitingEntry,
    WorkEmailCode,
)
from tajrobe_api.services.core_client import CoreError, get_core_client, privacy_request_id
from tajrobe_api.services.office_hour_service import OfficeHourService
from tajrobe_api.services.session_service import SessionService

log = logging.getLogger("tajrobe.dsr")


def _row(item: Base, *hide: str) -> dict[str, Any]:
    return {
        c.key: v
        if isinstance(v := getattr(item, c.key), (int, float, bool, list, dict))
        else str(v)
        for c in inspect(type(item)).column_attrs
        if c.key not in hide and getattr(item, c.key) is not None
    }


class DSRService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _mentor(self, user_id: str) -> MentorProfile | None:
        return await self.db.scalar(select(MentorProfile).where(MentorProfile.user_id == user_id))

    async def _all(self, model: type[Base], *where: Any) -> list[Any]:
        return list((await self.db.scalars(select(model).where(or_(*where)))).all())

    async def export_user_data(self, user_id: str) -> dict[str, Any]:
        """Everything this person gave or earned. Other people's words and names are left out."""
        mentor = await self._mentor(user_id)
        mid = mentor.id if mentor else uuid.UUID(int=0)
        mine = await self._all(SessionBooking, SessionBooking.mentee_id == user_id)
        hosted = await self._all(SessionBooking, SessionBooking.mentor_id == mid)
        ids = [b.id for b in mine]
        notes = await self._all(
            SessionNote, SessionNote.booking_id.in_([*ids, *(b.id for b in hosted)])
        )
        secret = ("payment_url",)
        others = (
            *secret,
            "mentee_id",
            "mentee_name",
            "pre_session_goal",
            "intake_answers",
            "pre_session_files",
            "preparation",
        )
        groups = await self._all(OfficeHour, OfficeHour.mentor_id == mid)
        return {
            "product": "tajrobe",
            "user_id": user_id,
            "exported_at": datetime.now(UTC).isoformat(),
            "mentor_profile": _row(mentor) if mentor else None,
            "offerings": [_row(x) for x in await self._all(Offering, Offering.mentor_id == mid)],
            "availability": [
                *(
                    _row(x)
                    for x in await self._all(AvailabilityRule, AvailabilityRule.mentor_id == mid)
                ),
                *(
                    _row(x)
                    for x in await self._all(
                        AvailabilityException, AvailabilityException.mentor_id == mid
                    )
                ),
            ],
            "sessions": [_row(b, *secret) for b in mine],
            "sessions_as_mentor": [_row(b, *others) for b in hosted],
            "session_notes": [_row(n) for n in notes],
            "attendance": [
                _row(x)
                for x in await self._all(AttendanceRecord, AttendanceRecord.user_id == user_id)
            ],
            "questions": [
                _row(x, *secret)
                for x in await self._all(QuestionThread, QuestionThread.mentee_id == user_id)
            ],
            "answers": [
                _row(x, *secret, "mentee_id", "mentee_name", "question_text", "question_transcript")
                for x in await self._all(QuestionThread, QuestionThread.mentor_id == mid)
            ],
            "reviews": [_row(x) for x in await self._all(Review, Review.mentee_id == user_id)],
            "group_sessions": [_row(x, "question_queue") for x in groups],
            "group_seats": [
                _row(x, *secret)
                for x in await self._all(OfficeHourSeat, OfficeHourSeat.user_id == user_id)
            ],
            "disputes": [
                _row(x, "resolution_notes")
                for x in await self._all(DisputeRecord, DisputeRecord.initiator_id == user_id)
            ],
            "reports": [
                _row(x, "reported_user_id", "resolution_notes", "resolved_by")
                for x in await self._all(SafetyReport, SafetyReport.reporter_id == user_id)
            ],
            "payouts": [
                _row(x) for x in await self._all(PayoutRecord, PayoutRecord.mentor_id == mid)
            ],
            "refunds": [
                _row(x) for x in await self._all(RefundRecord, RefundRecord.user_id == user_id)
            ],
            "waiting_for": [
                _row(x) for x in await self._all(WaitingEntry, WaitingEntry.user_id == user_id)
            ],
            "favourite_mentors": [
                _row(x)
                for x in await self._all(FavouriteMentor, FavouriteMentor.user_id == user_id)
            ],
            "files": [_row(x) for x in await self._all(Upload, Upload.user_id == user_id)],
        }

    async def open_items(self, user_id: str) -> int:
        """Sessions, questions and money that still involve this person."""
        mentor = await self._mentor(user_id)
        mid = mentor.id if mentor else uuid.UUID(int=0)
        bookings = await self._all(
            SessionBooking,
            and_(
                or_(SessionBooking.mentee_id == user_id, SessionBooking.mentor_id == mid),
                or_(
                    SessionBooking.status.in_(
                        ["awaiting_payment", "confirmed", "in_progress", "disputed"]
                    ),
                    SessionBooking.escrow_held,
                ),
            ),
        )
        questions = await self._all(
            QuestionThread,
            and_(
                or_(QuestionThread.mentee_id == user_id, QuestionThread.mentor_id == mid),
                QuestionThread.status.in_(["awaiting_payment", "pending"]),
            ),
        )
        groups = await self._all(
            OfficeHour, and_(OfficeHour.mentor_id == mid, OfficeHour.status == "scheduled")
        )
        seats = await self._all(
            OfficeHourSeat,
            and_(
                OfficeHourSeat.user_id == user_id,
                OfficeHourSeat.status.in_(["registered", "awaiting_payment"]),
                OfficeHourSeat.settled_at.is_(None),
            ),
        )
        money = [
            *await self._all(
                PayoutRecord, and_(PayoutRecord.mentor_id == mid, PayoutRecord.status == "pending")
            ),
            *await self._all(
                RefundRecord,
                and_(RefundRecord.user_id == user_id, RefundRecord.status == "pending"),
            ),
        ]
        return sum(map(len, (bookings, questions, groups, seats, money)))

    async def request_deletion(
        self, user_id: str, *, dsr_id: str | None = None, cancel_open: bool = True
    ) -> dict[str, Any]:
        """Erase now, or as soon as open sessions and money are settled. The caller commits."""
        if mentor := await self._mentor(user_id):
            mentor.is_active = False  # no new bookings from this moment
        if cancel_open:
            await self._cancel_upcoming(user_id, mentor)
        await self.db.flush()
        waiting = await self.open_items(user_id)
        if waiting:
            await self.db.execute(
                insert(DeletionRequest)
                .values(user_id=user_id, dsr_id=dsr_id, requested_at=datetime.now(UTC))
                .on_conflict_do_update(index_elements=["user_id"], set_={"dsr_id": dsr_id})
                if dsr_id
                else insert(DeletionRequest)
                .values(user_id=user_id, requested_at=datetime.now(UTC))
                .on_conflict_do_nothing()
            )
            return {"status": "scheduled", "open_items": waiting}
        await self.erase(user_id)
        await self._answer_erased(dsr_id)
        return {"status": "erased", "open_items": 0}

    async def _answer_erased(self, dsr_id: str | None) -> None:
        """The person's data is gone and stays gone, whatever Core says to the answer: that is still owed then."""
        if dsr_id is None:
            return
        answer: dict[str, Any] = {"dsr_id": dsr_id, "summary": {"erased": True}}
        try:
            await get_core_client().dsr_result(**answer)
        except CoreError as exc:
            await open_work.owe(self.db, open_work.RESULT, dsr_id, answer, exc)

    async def _cancel_upcoming(self, user_id: str, mentor: MentorProfile | None) -> None:
        now, sessions = datetime.now(UTC), SessionService(self.db)
        mid = mentor.id if mentor else uuid.UUID(int=0)
        for booking in await self._all(
            SessionBooking,
            and_(
                or_(SessionBooking.mentee_id == user_id, SessionBooking.mentor_id == mid),
                or_(
                    SessionBooking.status == "awaiting_payment",
                    and_(SessionBooking.status == "confirmed", SessionBooking.start_time_utc > now),
                ),
            ),
        ):
            by = "mentee" if booking.mentee_id == user_id else "mentor"
            await sessions.cancel(booking.id, by, "Account deleted", commit=False)
        groups = OfficeHourService(self.db)
        for session in await self._all(
            OfficeHour,
            and_(
                OfficeHour.mentor_id == mid,
                OfficeHour.status == "scheduled",
                OfficeHour.start_time_utc > now,
            ),
        ):
            await groups.cancel(session.id, commit=False)
        seats = await self.db.execute(
            select(OfficeHourSeat.office_hour_id)
            .join(OfficeHour, OfficeHour.id == OfficeHourSeat.office_hour_id)
            .where(OfficeHourSeat.user_id == user_id, OfficeHour.start_time_utc > now)
            .where(OfficeHourSeat.status.in_(["registered", "awaiting_payment"]))
        )
        for (id_,) in seats.all():
            await groups.cancel_seat(id_, user_id, commit=False)

    async def erase(self, user_id: str) -> None:
        """Remove the person. Amounts and dates stay for the books, under a random name."""
        tag = f"deleted_{uuid.uuid4().hex[:16]}"
        db, core = self.db, get_core_client()
        for upload in await self._all(Upload, Upload.user_id == user_id):
            await core.delete_file(upload.file_id)
            await db.delete(upload)
        await db.execute(
            update(SessionBooking)
            .where(SessionBooking.mentee_id == user_id)
            .values(
                mentee_id=tag,
                mentee_name=None,
                pre_session_goal="",
                intake_answers=[],
                pre_session_files=[],
                preparation={},
                meeting_url=None,
                cancellation_reason=None,
                payment_url=None,
            )
        )
        gone = select(SessionBooking.id).where(SessionBooking.mentee_id == tag)
        await db.execute(delete(SessionNote).where(SessionNote.booking_id.in_(gone)))
        await db.execute(
            update(QuestionThread)
            .where(QuestionThread.mentee_id == user_id)
            .values(
                mentee_id=tag,
                mentee_name=None,
                question_text="",
                question_transcript=None,
                transcript_lease_until=None,
                question_audio_file_id=None,
                answer_text=None,
                answer_audio_file_id=None,
                payment_url=None,
            )
        )
        await db.execute(
            update(Review).where(Review.mentee_id == user_id).values(mentee_id=tag, review_text="")
        )
        for model, column in (
            (AttendanceRecord, AttendanceRecord.user_id),
            (OfficeHourSeat, OfficeHourSeat.user_id),
            (RefundRecord, RefundRecord.user_id),
            (SafetyReport, SafetyReport.reported_user_id),
        ):
            await db.execute(update(model).where(column == user_id).values({column.key: tag}))
        await db.execute(
            update(DisputeRecord)
            .where(DisputeRecord.initiator_id == user_id)
            .values(initiator_id=tag, details="")
        )
        await db.execute(
            update(SafetyReport)
            .where(SafetyReport.reporter_id == user_id)
            .values(reporter_id=tag, details="")
        )
        await db.execute(delete(SlotHold).where(SlotHold.mentee_id == user_id))
        await db.execute(delete(WaitingEntry).where(WaitingEntry.user_id == user_id))
        await db.execute(delete(FavouriteMentor).where(FavouriteMentor.user_id == user_id))
        await db.execute(delete(AgentCall).where(AgentCall.user_id == user_id))
        await open_work.forget(db, user_id)
        await db.execute(
            delete(UserBlock).where(
                or_(UserBlock.blocker_id == user_id, UserBlock.blocked_id == user_id)
            )
        )
        await db.execute(
            delete(OutboxEvent).where(
                OutboxEvent.event_type == NOTICE, OutboxEvent.aggregate_id == user_id
            )
        )
        # published events only repeat what subscribers already have; drop ours that name the person
        await db.execute(
            delete(OutboxEvent)
            .where(or_(OutboxEvent.published_at.is_not(None), OutboxEvent.refused_at.is_not(None)))
            .where(
                or_(
                    OutboxEvent.payload["data"]["user_id"].as_string() == user_id,
                    OutboxEvent.payload["data"]["mentor_user_id"].as_string() == user_id,
                )
            )
        )
        for session in await self._all(OfficeHour, OfficeHour.question_queue.is_not(None)):
            kept = [q for q in session.question_queue if q.get("user_id") != user_id]
            if len(kept) != len(session.question_queue):
                session.question_queue = kept
        if mentor := await self._mentor(user_id):
            await self._erase_mentor(mentor, tag)
        await db.execute(delete(DeletionRequest).where(DeletionRequest.user_id == user_id))
        await db.flush()

    async def _erase_mentor(self, mentor: MentorProfile, tag: str) -> None:
        db = self.db
        hosted = select(SessionBooking.id).where(SessionBooking.mentor_id == mentor.id)
        await db.execute(delete(SessionNote).where(SessionNote.booking_id.in_(hosted)))
        await db.execute(
            update(SessionBooking)
            .where(SessionBooking.mentor_id == mentor.id)
            .values(meeting_url=None)
        )
        await db.execute(
            update(QuestionThread)
            .where(QuestionThread.mentor_id == mentor.id)
            .values(answer_text=None, answer_audio_file_id=None, decline_reason=None)
        )
        await db.execute(
            update(OfficeHour)
            .where(OfficeHour.mentor_id == mentor.id)
            .values(topic="", description="", meeting_url=None, question_queue=[])
        )
        await db.execute(
            update(Offering)
            .where(Offering.mentor_id == mentor.id)
            .values(title="", description="", intake_questions=[], is_active=False)
        )
        await db.execute(
            update(PayoutRecord)
            .where(PayoutRecord.mentor_id == mentor.id)
            .values(sheba_number=None)
        )
        for model in (AvailabilityRule, AvailabilityException, WorkEmailCode, WaitingEntry):
            await db.execute(delete(model).where(model.mentor_id == mentor.id))
        mentor.user_id, mentor.is_active = tag, False
        mentor.display_name = mentor.headline = mentor.bio = mentor.industry = ""
        mentor.company_name = mentor.meeting_url = mentor.sheba_payee_id = None
        mentor.work_email_hash = mentor.work_email_domain = None
        mentor.verified_work_email, mentor.skills = False, []

    async def handle_request(self, data: dict[str, Any]) -> None:
        """``core.dsr.requested``: a copy or a deletion, asked for in Resana's privacy centre."""
        dsr_id = privacy_request_id(data)
        if dsr_id is None:
            return
        user_id = (data.get("subject") or {}).get("user_id")
        core = get_core_client()
        if not user_id:  # Tajrobe knows people only by their Resana account
            await core.dsr_result(dsr_id=dsr_id, summary={"found": False})
        elif data.get("kind") == "delete":
            await self.request_deletion(str(user_id), dsr_id=dsr_id)
        else:
            export = await self.export_user_data(str(user_id))
            stored = await core.store_file(
                name="tajrobe-export.json",
                content_type="application/json",
                data=json.dumps(export, ensure_ascii=False, indent=2).encode(),
                purpose="dsr_export",
            )
            counts = {k: len(v) for k, v in export.items() if isinstance(v, list)}
            await core.dsr_result(
                dsr_id=dsr_id, summary=counts, export_file_id=str(stored["file_id"])
            )

    async def finish_waiting(self) -> int:
        """Erase the accounts whose last session or payment has settled."""
        done = 0
        waiting = [(r.user_id, r.dsr_id) for r in await self.db.scalars(select(DeletionRequest))]
        for user_id, dsr_id in waiting:
            try:
                if await self.open_items(user_id):
                    continue
                await self.erase(user_id)
                await self._answer_erased(dsr_id)
                await self.db.commit()
            except Exception as exc:
                # it stays open for the next round, and the other people's go on
                await self.db.rollback()
                log.error("a deletion is still open: dsr=%s %s", dsr_id, open_work.reason(exc))
                await self.db.execute(
                    update(DeletionRequest)
                    .where(DeletionRequest.user_id == user_id, DeletionRequest.failed_at.is_(None))
                    .values(failed_at=datetime.now(UTC))
                )
                await self.db.commit()
                continue
            done += 1
        return done
