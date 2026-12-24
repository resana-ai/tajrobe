"""Unit tests for corporate email verification, domain extraction, and privacy hashing."""

import pytest
from fastapi import HTTPException
from tajrobe_api.services.onboarding_service import (
    extract_domain,
    hash_email,
)


def test_hash_email_deterministic_and_clean():
    """Verify email hashing is deterministic, case-insensitive, and trims whitespace."""
    email1 = "engineer@TechCorp.io"
    email2 = "  ENGINEER@techcorp.io "
    hash1 = hash_email(email1)
    hash2 = hash_email(email2)
    assert hash1 == hash2
    assert len(hash1) == 64
    assert isinstance(hash1, str)


def test_extract_domain_valid_corporate():
    """Extract domain from valid corporate and institutional emails."""
    assert extract_domain("maryam@resana.ai") == "resana.ai"
    assert extract_domain("lead.dev@enterprise-cloud.de") == "enterprise-cloud.de"
    assert extract_domain("faculty@sharif.edu") == "sharif.edu"


def test_extract_domain_blocked_free_webmail():
    """Reject public webmail services (Gmail, Yahoo, Outlook, Proton, etc.)."""
    for blocked in ["user@gmail.com", "test@yahoo.com", "dev@proton.me", "ir@chmail.ir"]:
        with pytest.raises(HTTPException) as exc_info:
            extract_domain(blocked)
        assert exc_info.value.status_code == 400
        assert "Public webmail provider" in exc_info.value.detail


def test_extract_domain_invalid_format():
    """Reject malformed email strings."""
    invalid_emails = [
        "not-an-email",
        "@missing-local.com",
        "missing-domain@",
        "spaces in@email.com",
    ]
    for bad in invalid_emails:
        with pytest.raises(HTTPException) as exc_info:
            extract_domain(bad)
        assert exc_info.value.status_code == 400
        assert "Invalid email address format" in exc_info.value.detail
