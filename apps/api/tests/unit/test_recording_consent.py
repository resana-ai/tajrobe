"""Unit tests for dual-consent recording validator per FR-024."""

import pytest
from tajrobe_api.services.consent_validator import validate_recording_consent


def test_recording_allowed_when_both_consent():
    """Recording is allowed ONLY when both mentee and mentor affirm consent."""
    result = validate_recording_consent(mentee_consent=True, mentor_consent=True)
    assert result.is_recording_allowed is True
    assert result.mentee_consented is True
    assert result.mentor_consented is True


@pytest.mark.parametrize(
    "mentee,mentor",
    [
        (False, False),
        (True, False),
        (False, True),
        (None, True),
        (True, None),
        (None, None),
    ],
)
def test_recording_disabled_when_either_or_both_withhold_consent(mentee, mentor):
    """Recording strictly disabled if any participant does not explicitly consent."""
    result = validate_recording_consent(mentee_consent=mentee, mentor_consent=mentor)
    assert result.is_recording_allowed is False
