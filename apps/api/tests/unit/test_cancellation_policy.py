"""Unit tests for deterministic cancellation policy and notice window refunds (US7)."""

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from tajrobe_api.models.booking import SessionBooking
from tajrobe_api.services.cancellation_engine import CancellationEngine


def create_mock_booking(start_time_utc: datetime, price_toman: int = 1_000_000) -> SessionBooking:
    """Helper to instantiate SessionBooking model with snapshotted price."""
    return SessionBooking(
        id=uuid.uuid4(),
        booking_code="TB-TEST-CANCEL",
        mentor_id=uuid.uuid4(),
        mentee_id="mentee-unit-1",
        offering_id=uuid.uuid4(),
        start_time_utc=start_time_utc,
        end_time_utc=start_time_utc + timedelta(minutes=45),
        price_toman_snapshotted=price_toman,
        meeting_url="https://meet.example.com/room",
        pre_session_goal="تست سیاست کنسلی",
        status="confirmed",
    )


def test_mentee_cancellation_more_than_24h_prior():
    """Mentee cancels at T-25h: 100% full refund, 0% mentor compensation."""
    now = datetime(2026, 10, 15, 12, 0, tzinfo=UTC)
    start_time = now + timedelta(hours=25)
    booking = create_mock_booking(start_time, price_toman=500_000)

    result = CancellationEngine.evaluate_cancellation(
        booking, cancelled_by="mentee", current_time=now
    )

    assert result.refund_percentage == 100
    assert result.refund_amount_toman == 500_000
    assert result.mentor_compensation_toman == 0
    assert result.goodwill_credit_toman == 0
    assert result.mentor_credibility_penalty is False


def test_mentee_cancellation_less_than_24h_prior():
    """Mentee cancels at T-12h: 50% refund split, 50% mentor compensation."""
    now = datetime(2026, 10, 15, 12, 0, tzinfo=UTC)
    start_time = now + timedelta(hours=12)
    booking = create_mock_booking(start_time, price_toman=600_000)

    result = CancellationEngine.evaluate_cancellation(
        booking, cancelled_by="mentee", current_time=now
    )

    assert result.refund_percentage == 50
    assert result.refund_amount_toman == 300_000
    assert result.mentor_compensation_toman == 300_000
    assert result.goodwill_credit_toman == 0
    assert result.mentor_credibility_penalty is False


def test_mentor_cancellation_anytime():
    """Mentor cancels: 100% full refund + 10% goodwill credit to mentee, mentor penalty."""
    now = datetime(2026, 10, 15, 12, 0, tzinfo=UTC)
    start_time = now + timedelta(hours=48)
    booking = create_mock_booking(start_time, price_toman=1_000_000)

    result = CancellationEngine.evaluate_cancellation(
        booking, cancelled_by="mentor", current_time=now
    )

    assert result.refund_percentage == 100
    assert result.refund_amount_toman == 1_000_000
    assert result.mentor_compensation_toman == 0
    assert result.goodwill_credit_toman == 100_000
    assert result.mentor_credibility_penalty is True


def test_mentee_no_show_enforcement():
    """Mentee no-show (15m window): 0% refund, 100% mentor compensation."""
    now = datetime(2026, 10, 15, 12, 20, tzinfo=UTC)
    start_time = datetime(2026, 10, 15, 12, 0, tzinfo=UTC)
    booking = create_mock_booking(start_time, price_toman=800_000)

    result = CancellationEngine.evaluate_cancellation(
        booking, cancelled_by="mentee_no_show", current_time=now
    )

    assert result.refund_percentage == 0
    assert result.refund_amount_toman == 0
    assert result.mentor_compensation_toman == 800_000
    assert result.goodwill_credit_toman == 0
    assert result.mentor_credibility_penalty is False


def test_mentor_no_show_enforcement():
    """Mentor no-show: 100% refund + 10% goodwill credit to mentee, mentor penalty."""
    now = datetime(2026, 10, 15, 12, 20, tzinfo=UTC)
    start_time = datetime(2026, 10, 15, 12, 0, tzinfo=UTC)
    booking = create_mock_booking(start_time, price_toman=400_000)

    result = CancellationEngine.evaluate_cancellation(
        booking, cancelled_by="mentor_no_show", current_time=now
    )

    assert result.refund_percentage == 100
    assert result.refund_amount_toman == 400_000
    assert result.mentor_compensation_toman == 0
    assert result.goodwill_credit_toman == 40_000
    assert result.mentor_credibility_penalty is True


def test_invalid_cancelled_by_raises_error():
    """Invalid cancelled_by raises ValueError."""
    now = datetime.now(UTC)
    booking = create_mock_booking(now + timedelta(hours=10))
    with pytest.raises(ValueError, match="Unknown cancelled_by party"):
        CancellationEngine.evaluate_cancellation(
            booking, cancelled_by="unknown_party", current_time=now
        )
