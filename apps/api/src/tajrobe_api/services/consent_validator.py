"""Dual-consent recording validator per FR-024 and Acceptance Scenario 4."""

from dataclasses import dataclass


@dataclass
class ConsentResult:
    is_recording_allowed: bool
    mentee_consented: bool
    mentor_consented: bool
    reason: str


def validate_recording_consent(
    mentee_consent: bool | None,
    mentor_consent: bool | None,
) -> ConsentResult:
    """Validate dual-consent for session recording.

    Per FR-024: Recording and automated transcription MUST be disabled by default
    and MUST require affirmative, verifiable pre-session consent from BOTH participants.
    """
    m_ok = bool(mentee_consent is True)
    mentor_ok = bool(mentor_consent is True)

    if m_ok and mentor_ok:
        return ConsentResult(
            is_recording_allowed=True,
            mentee_consented=True,
            mentor_consented=True,
            reason="رضایت دوطرفه مربی و مراجع ثبت شد؛ امکان ضبط فعال است.",
        )

    missing: list[str] = []
    if not m_ok:
        missing.append("مراجع (Mentee)")
    if not mentor_ok:
        missing.append("مربی (Mentor)")

    return ConsentResult(
        is_recording_allowed=False,
        mentee_consented=m_ok,
        mentor_consented=mentor_ok,
        reason=f"ضبط غیرفعال است؛ عدم اعلام رضایت صریح از سوی: {', '.join(missing)}",
    )
