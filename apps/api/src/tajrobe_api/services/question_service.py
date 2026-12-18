"""One short question to a mentor, typed or spoken, answered within 72 hours or paid back."""

import logging
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.errors import Problem, not_found
from tajrobe_api.events.outbox import emit, notify
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering
from tajrobe_api.models.question import QuestionThread
from tajrobe_api.services import files, payments
from tajrobe_api.services.core_client import CoreError, get_core_client
from tajrobe_api.services.moderation_service import ModerationService
from tajrobe_api.services.people import may_contact, own_workspace

log = logging.getLogger("tajrobe.questions")
ANSWER_WITHIN = timedelta(hours=72)
FREE_PLAN_QUESTIONS = 5  # the default plan in deploy/resana/product.yaml
MAX_TRANSCRIPT_TRIES = 3
TRANSCRIPT_LEASE = timedelta(minutes=3)


class QuestionService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _monthly_limit(self, user_id: str, org_id: str | None) -> None:
        limit: int | None = FREE_PLAN_QUESTIONS
        if org_id:
            try:
                limits = (await get_core_client().entitlements(org_id)).get("limits") or {}
                limit = limits.get("questions_per_month", FREE_PLAN_QUESTIONS)
            except CoreError as exc:  # never more generous than the free plan when unsure
                log.warning("entitlements unavailable: %s", exc.code or exc.status)
        if limit is None:
            return
        month = datetime.now(UTC).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        asked = await self.db.scalar(
            select(func.count(QuestionThread.id))
            .where(QuestionThread.mentee_id == user_id, QuestionThread.created_at >= month)
            .where(QuestionThread.status.in_(["pending", "answered"]))
        )
        if (asked or 0) >= limit:
            raise Problem(409, "question_limit", f"Your plan allows {limit} questions a month")

    async def ask(
        self,
        *,
        user_id: str,
        offering_id: uuid.UUID,
        text: str,
        audio_file_id: str | None = None,
        org_id: str | None = None,
        name: str | None = None,
    ) -> QuestionThread:
        org_id = await own_workspace(user_id, org_id)
        offering = await self.db.get(Offering, offering_id)
        if offering is None or not offering.is_active or offering.offering_type != "short_question":
            raise not_found("Offering")
        mentor = await self.db.get(MentorProfile, offering.mentor_id)
        await may_contact(self.db, user_id, mentor)
        assert mentor is not None
        text = text.strip()
        if len(text) < 10 and not audio_file_id:
            raise Problem(422, "question_too_short", "Write at least 10 characters or record it")
        if audio_file_id:
            await files.owned(self.db, user_id, [audio_file_id], allowed=files.AUDIO)
        await self._monthly_limit(user_id, org_id)
        now = datetime.now(UTC)
        price = 0 if offering.is_free else offering.price_toman
        question = QuestionThread(
            id=uuid.uuid4(),
            offering_id=offering.id,
            mentor_id=mentor.id,
            mentee_id=user_id,
            mentee_name=name,
            org_id=org_id,
            question_text=ModerationService.sanitize_text(text),
            question_audio_file_id=audio_file_id,
            transcript_tries=0,
            price_toman=price,
            status="awaiting_payment" if price else "pending",
            deadline_at_utc=now + ANSWER_WITHIN,
            created_at=now,
            updated_at=now,
        )
        self.db.add(question)
        if price:
            await payments.open_checkout(question, org_id=org_id, path=f"/questions/{question.id}")
        else:
            self._received(question, mentor)
        await self.db.commit()
        return question

    def _received(self, question: QuestionThread, mentor: MentorProfile) -> None:
        notify(
            self.db,
            mentor.user_id,
            "question_received",
            title=("یک پرسش تازه دارید", "You have a new question"),
            body=("تا ۷۲ ساعت پاسخ دهید.", "Answer it within 72 hours."),
            path=f"/questions/{question.id}",
        )

    async def paid(self, question: QuestionThread) -> None:
        if question.status == "awaiting_payment":
            question.status = "pending"
            question.deadline_at_utc = datetime.now(UTC) + ANSWER_WITHIN
            mentor = await self.db.get(MentorProfile, question.mentor_id)
            assert mentor is not None
            self._received(question, mentor)
            return
        await payments.refund(self.db, question, question.price_toman)

    async def get(self, question_id: uuid.UUID, user_id: str) -> tuple[QuestionThread, str]:
        """The question and the caller's side of it; outsiders get the same 404 as a missing one."""
        question = await self.db.get(QuestionThread, question_id)
        if question is not None:
            if question.mentee_id == user_id:
                return question, "mentee"
            mentor = await self.db.get(MentorProfile, question.mentor_id)
            if (
                mentor is not None
                and mentor.user_id == user_id
                and question.status
                not in (
                    "awaiting_payment",
                    "unpaid",
                )
            ):
                return question, "mentor"
        raise not_found("Question")

    async def list_for(
        self, user_id: str, role: str, status: str | None, offset: int = 0, *, limit: int = 100
    ) -> list[QuestionThread]:
        stmt = select(QuestionThread)
        if role == "mentor":
            stmt = stmt.join(MentorProfile, MentorProfile.id == QuestionThread.mentor_id).where(
                MentorProfile.user_id == user_id,
                QuestionThread.status.not_in(["awaiting_payment", "unpaid"]),
            )
        else:
            stmt = stmt.where(QuestionThread.mentee_id == user_id)
        if status:
            stmt = stmt.where(QuestionThread.status == status)
        newest = stmt.order_by(QuestionThread.created_at.desc(), QuestionThread.id)
        rows = await self.db.scalars(newest.limit(limit).offset(offset))
        return list(rows.all())

    async def _open_for_mentor(self, question_id: uuid.UUID, user_id: str) -> QuestionThread:
        question, role = await self.get(question_id, user_id)
        if role != "mentor":
            raise Problem(403, "mentor_only", "Only the mentor can do this")
        await self.db.refresh(question, with_for_update=True)
        if question.status != "pending" or question.deadline_at_utc <= datetime.now(UTC):
            raise Problem(
                409, "question_closed", "This question is no longer waiting for an answer"
            )
        return question

    async def answer(
        self, question_id: uuid.UUID, user_id: str, text: str | None, audio_file_id: str | None
    ) -> QuestionThread:
        question = await self._open_for_mentor(question_id, user_id)
        text = (text or "").strip()
        if not text and not audio_file_id:
            raise Problem(422, "answer_empty", "Write or record an answer")
        if audio_file_id:
            await files.owned(self.db, user_id, [audio_file_id], allowed=files.AUDIO)
        question.status = "answered"
        question.answer_text = ModerationService.sanitize_text(text) if text else None
        question.answer_audio_file_id = audio_file_id
        question.answered_at_utc = question.closed_at_utc = datetime.now(UTC)
        await payments.owe_mentor(self.db, question, question.mentor_id, question.price_toman)
        emit(
            self.db,
            "tajrobe.question.answered",
            aggregate="question",
            id_=question.id,
            org_id=question.org_id,
            data={
                "question_id": str(question.id),
                "mentor_id": str(question.mentor_id),
                "user_id": question.mentee_id,
                "status": question.status,
            },
        )
        self._closed(question, ("پاسخ پرسش شما رسید", "Your question was answered"))
        await self.db.commit()
        return question

    def _closed(self, question: QuestionThread, title: tuple[str, str]) -> None:
        question.transcript_lease_until = None
        refund = question.paid_at is not None and question.status != "answered"
        notify(
            self.db,
            question.mentee_id,
            f"question_{question.status}",
            title=title,
            body=(
                "بازگشت پول ثبت شد و در انتظار انجام است." if refund else "پرسش را باز کنید.",
                "Your refund is recorded and waiting to be sent."
                if refund
                else "Open the question.",
            ),
            path=f"/questions/{question.id}",
        )

    async def decline(self, question_id: uuid.UUID, user_id: str, reason: str) -> QuestionThread:
        question = await self._open_for_mentor(question_id, user_id)
        question.status, question.decline_reason = "declined", reason[:255]
        question.closed_at_utc = datetime.now(UTC)
        await payments.refund(self.db, question, question.price_toman)
        self._closed(question, ("منتور به پرسش پاسخ نمی‌دهد", "The mentor declined your question"))
        await self.db.commit()
        return question

    async def expire(self, now: datetime | None = None) -> int:
        """Close questions nobody answered in time, and those nobody paid for."""
        now = now or datetime.now(UTC)
        rows = (
            await self.db.scalars(
                select(QuestionThread)
                .where(
                    or_(
                        (QuestionThread.status == "pending")
                        & (QuestionThread.deadline_at_utc <= now),
                        (QuestionThread.status == "awaiting_payment")
                        & (QuestionThread.payment_due_at <= now),
                    )
                )
                .with_for_update(skip_locked=True)
            )
        ).all()
        for question in rows:
            question.closed_at_utc = now
            if question.status == "awaiting_payment":
                question.status = "unpaid"
                continue
            question.status = "expired"
            await payments.refund(self.db, question, question.price_toman)
            self._closed(question, ("پرسش بی‌پاسخ ماند", "Nobody answered your question in time"))
        await self.db.commit()
        return len(rows)

    async def transcribe_waiting(self) -> int:
        """Claim one item at a time. A slow speech service must never block an answer or deletion."""
        done = 0
        attempted: set[uuid.UUID] = set()
        q = QuestionThread
        for _ in range(10):
            now = datetime.now(UTC)
            row = (
                await self.db.execute(
                    select(q.id, q.question_audio_file_id)
                    .where(
                        q.status == "pending",
                        q.question_audio_file_id.is_not(None),
                        or_(q.question_transcript.is_(None), func.btrim(q.question_transcript) == ""),
                        q.transcript_tries < MAX_TRANSCRIPT_TRIES,
                        or_(q.transcript_lease_until.is_(None), q.transcript_lease_until <= now),
                        q.id.not_in(attempted),
                    )
                    .order_by(q.created_at, q.id)
                    .limit(1)
                    .with_for_update(skip_locked=True)
                )
            ).first()
            if row is None:
                await self.db.commit()
                break
            question_id, file_id = row
            assert file_id is not None
            attempted.add(question_id)
            lease = now + TRANSCRIPT_LEASE
            await self.db.execute(
                update(q)
                .where(q.id == question_id)
                .values(
                    transcript_tries=q.transcript_tries + 1,
                    transcript_lease_until=lease,
                    question_transcript=None,
                )
            )
            await self.db.commit()
            clean = ""
            try:
                text = await get_core_client().transcribe(file_id=file_id)
                clean = ModerationService.sanitize_text(text).strip()
            except CoreError as exc:
                log.warning(
                    "transcription failed: question=%s %s", question_id, exc.code or exc.status
                )
            # An earlier worker, a closed question or an erased file must never be overwritten.
            saved = await self.db.scalar(
                update(q)
                .where(
                    q.id == question_id,
                    q.status == "pending",
                    q.question_audio_file_id == file_id,
                    q.transcript_lease_until == lease,
                )
                .values(question_transcript=clean or None, transcript_lease_until=None)
                .returning(q.id)
            )
            await self.db.commit()
            if saved is not None and clean:
                done += 1
        return done
