"""Real-time regex moderation service for anti-disintermediation masking (FR-041).

Screens and sanitizes phone numbers, Iranian Sheba accounts, debit/credit cards (Luhn checksum),
emails, and off-platform payment links.
"""

from __future__ import annotations

import re

# Persian and Arabic digit mappings to ASCII
PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"


def to_ascii_digits(text: str) -> str:
    """Convert Persian and Arabic numerals to ASCII standard 0-9 digits."""
    if not text:
        return ""
    result = list(text)
    for i in range(len(result)):
        ch = result[i]
        if ch in PERSIAN_DIGITS:
            result[i] = str(PERSIAN_DIGITS.index(ch))
        elif ch in ARABIC_DIGITS:
            result[i] = str(ARABIC_DIGITS.index(ch))
    return "".join(result)


def luhn_checksum(digits_str: str) -> bool:
    """Validate standard ISO/IEC 7812 Luhn mod-10 algorithm for 16-digit payment cards."""
    if len(digits_str) != 16 or not digits_str.isdigit():
        return False
    digits = [int(c) for c in digits_str]
    total = 0
    # From right to left (0-indexed from right): odd positions double
    for i, digit in enumerate(reversed(digits)):
        if i % 2 == 1:
            doubled = digit * 2
            total += (doubled - 9) if doubled > 9 else doubled
        else:
            total += digit
    return total % 10 == 0


# Regular expressions for sensitive contact & payment information
RE_EMAIL = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", re.IGNORECASE)

RE_SHEBA = re.compile(r"\bIR\s*(?:\d[\s-]*){24}\b", re.IGNORECASE)

RE_CARD = re.compile(r"\b(?:\d[\s-]*){16}\b")

RE_PHONE = re.compile(r"(?:(?:\+98|0098|98|0)\s*)?9[\s\d-]{8,14}\d")

RE_OFF_PLATFORM_LINKS = re.compile(
    r"(?:https?:\/\/)?(?:www\.)?(?:t(?:elegram)?\.me|wa\.me|api\.whatsapp\.com|instagram\.com|ig\.me|zarinpal\.com|idpay\.ir|pay\.ir|nextpay\.org|bahamta\.com|jibit\.ir)\/[^\s]+",
    re.IGNORECASE,
)


def _is_valid_phone_candidate(match_str: str) -> bool:
    """Validate that digit count in candidate phone match corresponds to an Iranian phone."""
    digits = re.sub(r"\D", "", match_str)
    # 09xxxxxxxxx has 11 digits, 989xxxxxxxxx has 12 digits, 00989xxxxxxxxx has 14 digits, 9xxxxxxxxx has 10 digits
    return bool(
        (len(digits) == 11 and digits.startswith("09"))
        or (len(digits) == 10 and digits.startswith("9"))
        or (len(digits) == 12 and digits.startswith("989"))
        or (len(digits) == 14 and digits.startswith("00989"))
    )


def _is_valid_sheba_candidate(match_str: str) -> bool:
    """Validate that digit count in candidate Sheba match is exactly 24 digits."""
    digits = re.sub(r"\D", "", match_str)
    return len(digits) == 24


def _is_valid_card_candidate(match_str: str) -> bool:
    """Validate that candidate 16-digit card passes the Luhn mod-10 algorithm."""
    digits = re.sub(r"\D", "", match_str)
    return len(digits) == 16 and luhn_checksum(digits)


class ModerationService:
    """Real-time sanitizer and detector for off-platform contact and payment details."""

    MASK_PHONE_FA = "[شماره تماس پنهان شد]"
    MASK_SHEBA_FA = "[شماره شبا پنهان شد]"
    MASK_CARD_FA = "[شماره کارت پنهان شد]"
    MASK_EMAIL_FA = "[ایمیل پنهان شد]"
    MASK_LINK_FA = "[لینک ارتباطی پنهان شد]"

    MASK_PHONE_EN = "[PHONE_MASKED]"
    MASK_SHEBA_EN = "[SHEBA_MASKED]"
    MASK_CARD_EN = "[CARD_MASKED]"
    MASK_EMAIL_EN = "[EMAIL_MASKED]"
    MASK_LINK_EN = "[LINK_MASKED]"

    @classmethod
    def detect_violations(cls, text: str) -> list[str]:
        """Detect any anti-disintermediation violations in the text."""
        if not text:
            return []

        normalized = to_ascii_digits(text)
        violations: list[str] = []

        if RE_EMAIL.search(text):
            violations.append("email")

        if RE_OFF_PLATFORM_LINKS.search(text):
            violations.append("payment_link")

        for match in RE_SHEBA.finditer(normalized):
            if _is_valid_sheba_candidate(match.group()):
                violations.append("sheba")
                break

        for match in RE_CARD.finditer(normalized):
            if _is_valid_card_candidate(match.group()):
                violations.append("card")
                break

        for match in RE_PHONE.finditer(normalized):
            if _is_valid_phone_candidate(match.group()):
                violations.append("phone")
                break

        return violations

    @classmethod
    def contains_disintermediation(cls, text: str) -> bool:
        """Return True if text contains any off-platform contact or payment patterns."""
        return len(cls.detect_violations(text)) > 0

    @classmethod
    def sanitize_text(cls, text: str, mask_persian: bool = True) -> str:
        """Sanitize text by replacing sensitive card, phone, Sheba, email, and off-platform links with mask badges."""
        if not text:
            return ""

        mask_phone = cls.MASK_PHONE_FA if mask_persian else cls.MASK_PHONE_EN
        mask_sheba = cls.MASK_SHEBA_FA if mask_persian else cls.MASK_SHEBA_EN
        mask_card = cls.MASK_CARD_FA if mask_persian else cls.MASK_CARD_EN
        mask_email = cls.MASK_EMAIL_FA if mask_persian else cls.MASK_EMAIL_EN
        mask_link = cls.MASK_LINK_FA if mask_persian else cls.MASK_LINK_EN

        sanitized = text

        # 1. Mask off-platform links
        sanitized = RE_OFF_PLATFORM_LINKS.sub(mask_link, sanitized)

        # 2. Mask emails
        sanitized = RE_EMAIL.sub(mask_email, sanitized)

        # 3. Sheba, Cards, and Phone Numbers operating on normalized digits
        normalized = to_ascii_digits(sanitized)

        # Mask Sheba
        matches_sheba = [
            m for m in RE_SHEBA.finditer(normalized) if _is_valid_sheba_candidate(m.group(0))
        ]
        for m in reversed(matches_sheba):
            start, end = m.span()
            sanitized = sanitized[:start] + mask_sheba + sanitized[end:]
            normalized = normalized[:start] + mask_sheba + normalized[end:]

        # Mask 16-digit Cards with Luhn Checksum
        matches_card = [
            m for m in RE_CARD.finditer(normalized) if _is_valid_card_candidate(m.group(0))
        ]
        for m in reversed(matches_card):
            start, end = m.span()
            sanitized = sanitized[:start] + mask_card + sanitized[end:]
            normalized = normalized[:start] + mask_card + normalized[end:]

        # Mask Phone numbers
        matches_phone = [
            m for m in RE_PHONE.finditer(normalized) if _is_valid_phone_candidate(m.group(0))
        ]
        for m in reversed(matches_phone):
            start, end = m.span()
            sanitized = sanitized[:start] + mask_phone + sanitized[end:]
            normalized = normalized[:start] + mask_phone + normalized[end:]

        return sanitized
