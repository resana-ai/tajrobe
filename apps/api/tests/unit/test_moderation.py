"""Unit tests for anti-disintermediation regex moderation and sanitization (T103, FR-041)."""

from tajrobe_api.services.moderation_service import ModerationService, to_ascii_digits


def test_to_ascii_digits():
    assert to_ascii_digits("۰۱۲۳۴۵۶۷۸۹") == "0123456789"
    assert to_ascii_digits("٠١٢٣٤٥٦٧٨٩") == "0123456789"
    assert to_ascii_digits("شماره ۰۹۱۲۳۴۵۶۷۸۹ است") == "شماره 09123456789 است"


def test_phone_masking_english_digits():
    raw_texts = [
        "با من تماس بگیرید: 09121234567 ممنون",
        "شماره واتساپ من: +989123456789",
        "تماس از خارج: 00989123456789",
        "شماره با خط تیره: 0912-345-6789",
        "شماره با فاصله: 0912 345 6789",
    ]

    for raw in raw_texts:
        assert ModerationService.contains_disintermediation(raw) is True
        violations = ModerationService.detect_violations(raw)
        assert "phone" in violations

        sanitized_fa = ModerationService.sanitize_text(raw, mask_persian=True)
        assert ModerationService.MASK_PHONE_FA in sanitized_fa
        assert "0912" not in sanitized_fa

        sanitized_en = ModerationService.sanitize_text(raw, mask_persian=False)
        assert ModerationService.MASK_PHONE_EN in sanitized_en
        assert "0912" not in sanitized_en


def test_phone_masking_persian_digits():
    raw = "لطفاً با شماره ۰۹۱۲۳۴۵۶۷۸۹ در بله هماهنگ کنید."
    assert ModerationService.contains_disintermediation(raw) is True
    assert "phone" in ModerationService.detect_violations(raw)

    sanitized = ModerationService.sanitize_text(raw, mask_persian=True)
    assert ModerationService.MASK_PHONE_FA in sanitized
    assert "۰۹۱۲۳۴۵۶۷۸۹" not in sanitized


def test_sheba_masking():
    raw_sheba_plain = "شماره شبا من IR120120000000001234567890 است."
    assert ModerationService.contains_disintermediation(raw_sheba_plain) is True
    assert "sheba" in ModerationService.detect_violations(raw_sheba_plain)

    sanitized = ModerationService.sanitize_text(raw_sheba_plain, mask_persian=True)
    assert ModerationService.MASK_SHEBA_FA in sanitized
    assert "120120000000001234567890" not in sanitized

    # Sheba with spaces
    raw_sheba_spaced = "واریز به ir 12 0120 0000 0000 1234 5678 90"
    sanitized_spaced = ModerationService.sanitize_text(raw_sheba_spaced, mask_persian=False)
    assert ModerationService.MASK_SHEBA_EN in sanitized_spaced


def test_email_masking():
    raw = "رزومه را به mentor.alireza+work@example.com ایمیل کنید."
    assert ModerationService.contains_disintermediation(raw) is True
    assert "email" in ModerationService.detect_violations(raw)

    sanitized = ModerationService.sanitize_text(raw, mask_persian=True)
    assert ModerationService.MASK_EMAIL_FA in sanitized
    assert "mentor.alireza" not in sanitized


def test_off_platform_and_payment_links():
    links = [
        "در تلگرام پیام دهید: https://t.me/ali_dev_channel",
        "لینک واتساپ: wa.me/989123456789",
        "اینستاگرام من: instagram.com/mohammad_mentor",
        "پرداخت مستقیم با زرین پال: https://zarinpal.com/pg/sample_link",
        "آیدی پی: idpay.ir/sample_pay",
    ]

    for link_text in links:
        assert ModerationService.contains_disintermediation(link_text) is True
        violations = ModerationService.detect_violations(link_text)
        assert any(v in violations for v in ["payment_link", "phone"])

        sanitized = ModerationService.sanitize_text(link_text, mask_persian=True)
        assert (
            ModerationService.MASK_LINK_FA in sanitized
            or ModerationService.MASK_PHONE_FA in sanitized
        )


def test_clean_benign_text():
    clean_text = (
        "سلام، در جلسه فردا قصد دارم درباره معماری مایکروسرویس‌ها در کوبرنتیز با شما مشورت کنم."
    )
    assert ModerationService.contains_disintermediation(clean_text) is False
    assert ModerationService.detect_violations(clean_text) == []
    assert ModerationService.sanitize_text(clean_text) == clean_text
