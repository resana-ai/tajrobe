"""Turn a held time into a session: free ones at once, paid ones when Core reports the payment."""

from __future__ import annotations

import secrets
import uuid
from datetime import UTC, datetime

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.errors import Problem, not_found
from tajrobe_api.events.outbox import emit, notify
from tajrobe_api.models.booking import SessionBooking
from tajrobe_api.models.hold import SlotHold
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering
from tajrobe_api.schemas.booking import (
    AttachedFile,
    BookingDetailResponse,
    BookingResponse,
    CreateBookingRequest,
    Preparation,
    ProposedTime,
)
from tajrobe_api.services import files, payments, rooms
from tajrobe_api.services.availability_engine import busy_times, lock_mentor
from tajrobe_api.services.moderation_service import ModerationService
from tajrobe_api.services.people import may_contact, own_workspace

MAX_FREE_SESSIONS = 2
CODE_LETTERS = "23456789ABCDEFGHJKMNPQRSTVWXYZ"  # no 0/O, 1/I/L or U


def new_code() -> str:
    return "TJB-" + "".join(secrets.choice(CODE_LETTERS) for _ in range(8))


class BookingService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_booking(
        self,
        req: CreateBookingRequest,
        mentee_id: str,
        org_id: str | None = None,
        mentee_name: str | None = None,
    ) -> BookingResponse:
        org_id = await own_workspace(mentee_id, org_id)
        hold = await self.session.scalar(
            select(SlotHold).where(SlotHold.id == req.hold_id).with_for_update()
        )
        if hold is None or hold.mentee_id != mentee_id:
            raise not_found("Hold")
        now = datetime.now(UTC)
        if hold.expires_at_utc <= now or hold.status != "active":
            raise Problem(410, "hold_expired", "This time is no longer held. Choose a time again")
        offering = await self.session.get(Offering, hold.offering_id)
        if offering is None or not offering.is_active:
            raise not_found("Offering")
        mentor = await lock_mentor(self.session, hold.mentor_id)
        await may_contact(self.session, mentee_id, mentor)
        price = 0 if offering.is_free else offering.price_toman
        if price == 0:
            await self._free_limit(mentee_id)
        attached = await files.owned(
            self.session, mentee_id, req.attachment_file_ids, allowed=files.DOCUMENTS
        )
        booking = SessionBooking(
            id=uuid.uuid4(),
            booking_code=new_code(),
            offering_id=offering.id,
            mentor_id=hold.mentor_id,
            mentee_id=mentee_id,
            mentee_name=mentee_name,
            org_id=org_id,
            start_time_utc=hold.start_time_utc,
            end_time_utc=hold.end_time_utc,
            price_toman_snapshotted=price,
            cancellation_policy={
                "tier": "standard",
                "full_refund_hours_before": 24,
                "late_cancellation_refund_percent": 50,
                "snapshotted_at": now.isoformat(),
            },
            status="awaiting_payment",
            pre_session_goal=ModerationService.sanitize_text(req.pre_session_goal),
            intake_answers=req.answers,
            pre_session_files=[{"file_id": f.file_id, "file_name": f.file_name} for f in attached],
            escrow_held=False,
        )
        self.session.add(booking)
        hold.status = "converted"
        if price == 0:
            await self._confirm(booking)
        else:
            await payments.open_checkout(booking, org_id=org_id, path=f"/sessions/{booking.id}")
        await self.session.commit()
        return BookingResponse(
            booking_id=booking.id,
            booking_code=booking.booking_code,
            status=booking.status,
            checkout_url=booking.payment_url,
        )

    async def _free_limit(self, mentee_id: str) -> None:
        active = await self.session.scalar(
            select(func.count(SessionBooking.id))
            .where(SessionBooking.mentee_id == mentee_id)
            .where(SessionBooking.status.in_(["confirmed", "in_progress"]))
            .where(SessionBooking.price_toman_snapshotted == 0)
        )
        if (active or 0) >= MAX_FREE_SESSIONS:
            raise Problem(
                409,
                "free_session_limit",
                f"You already have {MAX_FREE_SESSIONS} free sessions ahead",
            )

    async def _confirm(self, booking: SessionBooking) -> None:
        mentor = await self.session.get(MentorProfile, booking.mentor_id)
        assert mentor is not None
        booking.status = "confirmed"
        booking.meeting_url = mentor.meeting_url or rooms.new_room()
        booking.escrow_held = booking.paid_at is not None
        emit(
            self.session,
            "tajrobe.session.booked",
            aggregate="session",
            id_=booking.id,
            org_id=booking.org_id,
            data={
                "session_id": str(booking.id),
                "mentor_id": str(booking.mentor_id),
                "mentor_user_id": mentor.user_id,
                "user_id": booking.mentee_id,
                "starts_at": booking.start_time_utc.isoformat(),
                "ends_at": booking.end_time_utc.isoformat(),
                "status": booking.status,
            },
        )
        path = f"/sessions/{booking.id}"
        notify(
            self.session,
            booking.mentee_id,
            "session_booked",
            title=("جلسهٔ شما قطعی شد", "Your session is confirmed"),
            body=("زمان و جزئیات جلسه را ببینید.", "See the time and details."),
            path=path,
        )
        link = bool(booking.meeting_url)
        notify(
            self.session,
            mentor.user_id,
            "session_booked",
            title=("یک جلسهٔ تازه دارید", "You have a new session"),
            body=(
                "هدف جلسه را بخوانید." if link else "لینک جلسه را اضافه کنید.",
                "Read what they want to cover." if link else "Add the meeting link.",
            ),
            path=path,
        )

    async def paid(self, booking: SessionBooking) -> None:
        """Core reports the payment. If the time was let go meanwhile, the money is owed back."""
        await lock_mentor(self.session, booking.mentor_id)
        taken = await busy_times(
            self.session,
            booking.mentor_id,
            booking.start_time_utc,
            booking.end_time_utc,
            except_booking=booking.id,
        )
        late = (
            booking.start_time_utc <= datetime.now(UTC)
            or booking.payment_due_at is None
            or (booking.paid_at or datetime.now(UTC)) > booking.payment_due_at
        )
        if booking.status == "awaiting_payment" and not taken and not late:
            await self._confirm(booking)
            return
        if booking.status == "awaiting_payment":
            booking.status = "expired"
        booking.refund_amount_toman = booking.price_toman_snapshotted
        await payments.refund(self.session, booking, booking.price_toman_snapshotted)
        notify(
            self.session,
            booking.mentee_id,
            "payment_late",
            title=("زمان جلسه دیگر آزاد نبود", "The time was no longer free"),
            body=(
                "پرداخت شما دیر رسید. بازگشت پول ثبت شد و در انتظار انجام است.",
                "Your payment arrived late. Your refund is recorded and waiting to be sent.",
            ),
            path=f"/sessions/{booking.id}",
        )

    async def expire_unpaid(self, now: datetime | None = None) -> int:
        """Free the times nobody paid for."""
        rows = (
            await self.session.scalars(
                select(SessionBooking)
                .where(SessionBooking.status == "awaiting_payment")
                .where(
                    or_(
                        SessionBooking.payment_due_at <= (now or datetime.now(UTC)),
                        SessionBooking.payment_due_at.is_(None),
                    )
                )
                .with_for_update(skip_locked=True)
            )
        ).all()
        for booking in rows:
            booking.status = "expired"
        await self.session.commit()
        return len(rows)

    @staticmethod
    def _of(user_id: str, role: str) -> Select[tuple[SessionBooking]]:
        stmt = select(SessionBooking)
        if role == "mentor":
            stmt = stmt.join(MentorProfile, MentorProfile.id == SessionBooking.mentor_id).where(
                MentorProfile.user_id == user_id,
                SessionBooking.status.not_in(["awaiting_payment", "expired"]),
            )
        else:
            stmt = stmt.where(SessionBooking.mentee_id == user_id)
        return stmt

    async def count_for(self, user_id: str, role: str) -> int:
        mine = self._of(user_id, role).subquery()
        return await self.session.scalar(select(func.count()).select_from(mine)) or 0

    async def list_for(
        self, user_id: str, role: str, limit: int = 50, offset: int = 0
    ) -> list[BookingDetailResponse]:
        newest = self._of(user_id, role).order_by(
            SessionBooking.start_time_utc.desc(), SessionBooking.id
        )
        rows = await self.session.scalars(newest.limit(limit).offset(offset))
        return [await self.detail(b, role) for b in rows.all()]

    async def detail(self, booking: SessionBooking, role: str) -> BookingDetailResponse:
        mentor = await self.session.get(MentorProfile, booking.mentor_id)
        offering = await self.session.get(Offering, booking.offering_id)
        assert mentor is not None and offering is not None
        live = booking.status in ("confirmed", "in_progress")
        return BookingDetailResponse(
            id=booking.id,
            booking_code=booking.booking_code,
            status=booking.status,
            role=role,
            mentor_id=mentor.id,
            mentor_name=mentor.display_name,
            offering_title=offering.title,
            start_time_utc=booking.start_time_utc,
            end_time_utc=booking.end_time_utc,
            room=rooms.provider(booking.meeting_url) if live else None,
            has_meeting_link=live and bool(booking.meeting_url),
            mentee_name=booking.mentee_name if role == "mentor" else None,
            price_toman=booking.price_toman_snapshotted,
            pre_session_goal=booking.pre_session_goal,
            intake_questions=offering.intake_questions or [],
            intake_answers=booking.intake_answers or [],
            files=[AttachedFile(**f) for f in booking.pre_session_files or []],
            preparation=Preparation(**booking.preparation) if booking.preparation else None,
            escrow_held=booking.escrow_held,
            paid=booking.paid_at is not None,
            receipt_id=booking.payment_id if role == "mentee" and booking.paid_at else None,
            checkout_url=booking.payment_url
            if (
                role == "mentee"
                and booking.status == "awaiting_payment"
                and booking.payment_due_at
                and booking.payment_due_at > datetime.now(UTC)
            )
            else None,
            payment_due_at=booking.payment_due_at if booking.status == "awaiting_payment" else None,
            dispute_deadline_at=booking.dispute_deadline_at,
            reschedule_proposals=[ProposedTime(**t) for t in booking.reschedule_proposals or []],
            has_connection_rescheduled=booking.has_connection_rescheduled,
            refund_amount_toman=booking.refund_amount_toman,
            cancelled_by=booking.cancelled_by,
            cancellation_reason=booking.cancellation_reason,
        )
