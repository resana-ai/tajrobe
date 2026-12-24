from tajrobe_api.ai.pii import PIIMasker


def test_personal_details_are_masked_before_text_reaches_a_model():
    masked = PIIMasker().mask_text(
        "شماره تماس من ۰۹۱۲۳۴۵۶۷۸۹ و ایمیل ali@example.com است. "
        "کد ملی من ۰۰۱۴۵۲۳۶۹۸ و شبا IR120170000000111122223333 می‌باشد. "
        "لینک پرداخت: https://zarinpal.com/pg/sample"
    )
    for label in ("PHONE", "EMAIL", "NATIONAL_ID", "IBAN", "PAYMENT_LINK"):
        assert f"[{label}_MASKED]" in masked
    assert "۰۹۱۲۳۴۵۶۷۸۹" not in masked
    assert "ali@example.com" not in masked
