"""Unit tests for Luhn checksum card validation and CoreClient adapter toggles (T025)."""

from tajrobe_api.services.moderation_service import ModerationService, luhn_checksum


def test_luhn_checksum_algorithm():
    """Verify standard Luhn mod-10 algorithm for valid and invalid card strings."""
    # Valid cards
    assert luhn_checksum("6037991122334455") is True
    assert luhn_checksum("5022291012345672") is True
    assert luhn_checksum("4532015112830366") is True

    # Invalid check digits
    assert luhn_checksum("6037991122334456") is False
    assert luhn_checksum("5022291012345671") is False

    # Invalid lengths
    assert luhn_checksum("603799112233445") is False
    assert luhn_checksum("60379911223344551") is False
    assert luhn_checksum("abcdefghijklmnop") is False


def test_moderation_service_card_detection_and_masking():
    """Verify card violation detection and masking in text."""
    # Text with valid card in Persian format
    persian_card_text = "شماره کارت من برای واریز: ۶۰۳۷-۹۹۱۱-۲۲۳۳-۴۴۵۵ است."
    assert ModerationService.contains_disintermediation(persian_card_text) is True
    violations = ModerationService.detect_violations(persian_card_text)
    assert "card" in violations

    sanitized = ModerationService.sanitize_text(persian_card_text, mask_persian=True)
    assert "[شماره کارت پنهان شد]" in sanitized
    assert "۶۰۳۷" not in sanitized

    # Text with valid card in English format
    en_card_text = "Please deposit to 5022 2910 1234 5672 thank you"
    assert "card" in ModerationService.detect_violations(en_card_text)
    sanitized_en = ModerationService.sanitize_text(en_card_text, mask_persian=False)
    assert "[CARD_MASKED]" in sanitized_en
    assert "5022" not in sanitized_en

    # 16-digit sequence that fails Luhn checksum should NOT be marked as card
    invalid_16_text = "Reference serial code: 1111-2222-3333-4445."
    violations_invalid = ModerationService.detect_violations(invalid_16_text)
    assert "card" not in violations_invalid
    sanitized_invalid = ModerationService.sanitize_text(invalid_16_text)
    assert "[شماره کارت پنهان شد]" not in sanitized_invalid
    assert "1111-2222-3333-4445" in sanitized_invalid
