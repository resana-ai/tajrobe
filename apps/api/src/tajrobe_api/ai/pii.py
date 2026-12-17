"""In-service PII Masking utility for Tajrobe AI calls.

Implements belt-and-suspenders client-side PII sanitization before sending
messages to the shared LiteLLM gateway.
"""

from __future__ import annotations

import re
from typing import Any

from tajrobe_api.services.moderation_service import (
    RE_CARD,
    RE_EMAIL,
    RE_OFF_PLATFORM_LINKS,
    RE_PHONE,
    RE_SHEBA,
    _is_valid_card_candidate,
    _is_valid_phone_candidate,
    _is_valid_sheba_candidate,
    to_ascii_digits,
)

RE_NATIONAL_ID = re.compile(r"\b(?:\d{10}|\d{3}[-\s]?\d{6}[-\s]?\d{1})\b")


class PIIMasker:
    """Sanitizes sensitive data from prompt inputs and conversation messages."""

    def __init__(self, mask_types: list[str] | None = None, enabled: bool = True) -> None:
        self.enabled = enabled
        self.mask_types = set(
            mask_types or ["iran_mobile", "iran_national_id", "iban", "email", "payment_link"]
        )

    def mask_text(self, text: str) -> str:
        """Apply active mask types to text."""
        if not self.enabled or not text:
            return text

        result = text
        normalized = to_ascii_digits(text)

        # 1. Emails
        if "email" in self.mask_types:
            for match in RE_EMAIL.finditer(text):
                result = result.replace(match.group(), "[EMAIL_MASKED]")

        # 2. Payment links & bank cards
        if "payment_link" in self.mask_types:
            for match in RE_OFF_PLATFORM_LINKS.finditer(text):
                result = result.replace(match.group(), "[PAYMENT_LINK_MASKED]")

            for match in RE_CARD.finditer(normalized):
                if _is_valid_card_candidate(match.group()):
                    start, end = match.span()
                    raw_in_orig = text[start:end]
                    result = result.replace(raw_in_orig, "[CARD_MASKED]")

        # 3. Sheba / IBAN
        if "iban" in self.mask_types:
            for match in RE_SHEBA.finditer(normalized):
                if _is_valid_sheba_candidate(match.group()):
                    start, end = match.span()
                    raw_in_orig = text[start:end]
                    result = result.replace(raw_in_orig, "[IBAN_MASKED]")

        # 4. Mobile
        if "iran_mobile" in self.mask_types:
            for match in RE_PHONE.finditer(normalized):
                if _is_valid_phone_candidate(match.group()):
                    start, end = match.span()
                    raw_in_orig = text[start:end]
                    result = result.replace(raw_in_orig, "[PHONE_MASKED]")

        # 5. National ID (10 digits)
        if "iran_national_id" in self.mask_types:
            for match in RE_NATIONAL_ID.finditer(normalized):
                digits = re.sub(r"\D", "", match.group())
                if len(digits) == 10:
                    start, end = match.span()
                    raw_in_orig = text[start:end]
                    if raw_in_orig not in result:
                        continue
                    result = result.replace(raw_in_orig, "[NATIONAL_ID_MASKED]")

        return result

    def mask_messages(self, messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Sanitize PII across a list of chat completion messages."""
        if not self.enabled:
            return messages

        masked: list[dict[str, Any]] = []
        for msg in messages:
            new_msg = dict(msg)
            content = new_msg.get("content")
            if isinstance(content, str):
                new_msg["content"] = self.mask_text(content)
            elif isinstance(content, list):
                new_parts = []
                for part in content:
                    if isinstance(part, dict) and part.get("type") == "text":
                        new_part = dict(part)
                        new_part["text"] = self.mask_text(part.get("text", ""))
                        new_parts.append(new_part)
                    else:
                        new_parts.append(part)
                new_msg["content"] = new_parts
            masked.append(new_msg)
        return masked
