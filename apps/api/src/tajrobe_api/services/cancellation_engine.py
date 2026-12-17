"""Deterministic Cancellation Engine and Policy Evaluation for Tajrobe."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from tajrobe_api.models.booking import SessionBooking


@dataclass
class CancellationResult:
    refund_percentage: int
    refund_amount_toman: int
    mentor_compensation_toman: int
    goodwill_credit_toman: int
    reason_summary: str
    mentor_credibility_penalty: bool


class CancellationEngine:
    @staticmethod
    def evaluate_cancellation(
        booking: SessionBooking,
        cancelled_by: str,
        current_time: datetime | None = None,
    ) -> CancellationResult:
        """Deterministically compute refund, mentor compensation, and goodwill credit."""
        now = current_time or datetime.now(UTC)
        start_time = booking.start_time_utc
        if start_time.tzinfo is None:
            start_time = start_time.replace(tzinfo=UTC)
        if now.tzinfo is None:
            now = now.replace(tzinfo=UTC)

        price = booking.price_toman_snapshotted

        if cancelled_by == "reschedule_declined":
            # the mentor asked to move the session, so saying no costs the mentee nothing
            return CancellationResult(
                refund_percentage=100,
                refund_amount_toman=price,
                mentor_compensation_toman=0,
                goodwill_credit_toman=0,
                reason_summary="Mentee declined the mentor's new times: 100% refund.",
                mentor_credibility_penalty=False,
            )

        if cancelled_by == "mentee":
            hours_before = (start_time - now).total_seconds() / 3600.0
            if hours_before >= 24.0:
                # >= 24h: 100% full refund
                return CancellationResult(
                    refund_percentage=100,
                    refund_amount_toman=price,
                    mentor_compensation_toman=0,
                    goodwill_credit_toman=0,
                    reason_summary="Mentee cancelled >= 24 hours prior: 100% full refund.",
                    mentor_credibility_penalty=False,
                )
            else:
                # < 24h: 50% refund split
                refund_amt = price // 2
                mentor_comp = price - refund_amt
                return CancellationResult(
                    refund_percentage=50,
                    refund_amount_toman=refund_amt,
                    mentor_compensation_toman=mentor_comp,
                    goodwill_credit_toman=0,
                    reason_summary="Mentee cancelled < 24 hours prior: 50% partial refund.",
                    mentor_credibility_penalty=False,
                )

        elif cancelled_by == "mentor":
            # Mentor cancel: 100% refund to mentee + 10% goodwill platform credit
            goodwill = int(price * 0.10) if price > 0 else 0
            return CancellationResult(
                refund_percentage=100,
                refund_amount_toman=price,
                mentor_compensation_toman=0,
                goodwill_credit_toman=goodwill,
                reason_summary="Mentor cancelled session: 100% refund + 10% goodwill credit to mentee.",
                mentor_credibility_penalty=True,
            )

        elif cancelled_by == "mentee_no_show":
            # Mentee no-show (15m window passed): 0% refund, 100% mentor compensation
            return CancellationResult(
                refund_percentage=0,
                refund_amount_toman=0,
                mentor_compensation_toman=price,
                goodwill_credit_toman=0,
                reason_summary="Mentee no-show: 0% refund, mentor receives full compensation.",
                mentor_credibility_penalty=False,
            )

        elif cancelled_by == "mentor_no_show":
            # Mentor no-show: 100% refund + 10% goodwill credit
            goodwill = int(price * 0.10) if price > 0 else 0
            return CancellationResult(
                refund_percentage=100,
                refund_amount_toman=price,
                mentor_compensation_toman=0,
                goodwill_credit_toman=goodwill,
                reason_summary="Mentor no-show: 100% refund + 10% goodwill credit to mentee.",
                mentor_credibility_penalty=True,
            )

        else:
            raise ValueError(f"Unknown cancelled_by party: {cancelled_by}")
