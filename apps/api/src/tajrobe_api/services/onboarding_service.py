"""Mentor Onboarding Service: profile management, company privacy, and corporate email verification."""

from __future__ import annotations

import hashlib
import re
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from tajrobe_api.errors import Problem
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering
from tajrobe_api.models.safety import WorkEmailCode
from tajrobe_api.schemas.onboarding import (
    ConfirmEmailRequest,
    ConfirmEmailResponse,
    MentorApplyRequest,
    MentorProfileUpdateRequest,
    VerifyEmailRequest,
    VerifyEmailResponse,
)
from tajrobe_api.services.core_client import get_core_client

# Blocked public / free consumer email providers
BLOCKED_EMAIL_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "ymail.com",
    "hotmail.com",
    "outlook.com",
    "live.com",
    "msn.com",
    "icloud.com",
    "me.com",
    "proton.me",
    "protonmail.com",
    "mail.ru",
    "aol.com",
    "zoho.com",
    "gmx.com",
    "yandex.ru",
    "chmail.ir",
}

MAX_OTP_ATTEMPTS = 5
CODE_VALID = timedelta(minutes=10)


def _hash_code(mentor_id: uuid.UUID, code: str) -> str:
    return hashlib.sha256(f"{mentor_id}:{code}".encode()).hexdigest()


def hash_email(email: str) -> str:
    """Compute deterministic SHA-256 hash of normalized email."""
    normalized = email.strip().lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def extract_domain(email: str) -> str:
    """Extract and validate domain from email address."""
    email = email.strip().lower()
    match = re.match(r"^[^@\s]+@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})$", email)
    if not match:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email address format",
        )
    domain = match.group(1).lower()
    if domain in BLOCKED_EMAIL_DOMAINS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Public webmail provider '{domain}' cannot be used for corporate affiliation verification. Please use an official work domain.",
        )
    return domain


class MentorOnboardingService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_mentor_by_user_id(self, user_id: str) -> MentorProfile | None:
        """Archived offers stay on old bookings, outside the current catalogue."""
        stmt = (
            select(MentorProfile)
            .where(MentorProfile.user_id == user_id)
            .options(selectinload(MentorProfile.offerings.and_(Offering.is_active)))
        )
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def apply_as_mentor(self, user_id: str, data: MentorApplyRequest) -> MentorProfile:
        """Create a new mentor application for the current user."""
        existing = await self.get_mentor_by_user_id(user_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Mentor profile already exists for this account. Use update profile instead.",
            )

        mentor = MentorProfile(
            user_id=user_id,
            display_name=data.display_name,
            headline=data.headline,
            bio=data.bio,
            years_experience=data.years_experience,
            industry=data.industry,
            company_display_mode=data.company_display_mode,
            company_name=data.company_name,
            timezone=data.timezone,
            skills=data.skills,
            sheba_payee_id=data.sheba_payee_id,
            meeting_url=data.meeting_url,
            is_active=True,
        )
        self.db.add(mentor)
        await self.db.commit()
        loaded = await self.get_mentor_by_user_id(user_id)
        return loaded or mentor

    async def update_profile(
        self, mentor: MentorProfile, data: MentorProfileUpdateRequest
    ) -> MentorProfile:
        """Update mentor profile attributes."""
        given = data.model_fields_set  # an explicit null empties an optional field
        if "meeting_url" in given:
            mentor.meeting_url = data.meeting_url or None
        if data.display_name is not None:
            mentor.display_name = data.display_name
        if data.headline is not None:
            mentor.headline = data.headline
        if data.bio is not None:
            mentor.bio = data.bio
        if data.years_experience is not None:
            mentor.years_experience = data.years_experience
        if data.industry is not None:
            mentor.industry = data.industry
        if data.company_display_mode is not None:
            mentor.company_display_mode = data.company_display_mode
        if "company_name" in given and data.company_name != mentor.company_name:
            mentor.company_name = data.company_name or None
            # the badge vouches for the company that was checked, not for a new one
            mentor.verified_work_email = False
            mentor.work_email_hash = mentor.work_email_domain = None
        if data.vacation_mode is not None:
            mentor.vacation_mode = data.vacation_mode
            if not data.vacation_mode:
                mentor.vacation_return_date = None
        if data.vacation_return_date is not None:
            mentor.vacation_return_date = data.vacation_return_date
        if "sheba_payee_id" in given:
            mentor.sheba_payee_id = data.sheba_payee_id
        if data.skills is not None:
            mentor.skills = data.skills
        if data.timezone is not None:
            mentor.timezone = data.timezone

        mentor.updated_at = datetime.now(UTC)
        await self.db.commit()
        loaded = await self.get_mentor_by_user_id(mentor.user_id)
        return loaded or mentor

    async def request_email_verification(
        self, mentor: MentorProfile, request: VerifyEmailRequest
    ) -> VerifyEmailResponse:
        """Send a six-digit code to the work address. Only hashes of the address and code are kept."""
        domain = extract_domain(request.corporate_email)
        code = f"{secrets.randbelow(1_000_000):06d}"
        now = datetime.now(UTC)
        previous = await self.db.get(WorkEmailCode, mentor.id)
        if previous and previous.expires_at - CODE_VALID > now - timedelta(minutes=1):
            raise Problem(429, "code_just_sent", "Wait a minute before asking for another code")
        values = {
            "email_hash": hash_email(request.corporate_email),
            "code_hash": _hash_code(mentor.id, code),
            "attempts": 0,
            "expires_at": now + CODE_VALID,
        }
        await self.db.execute(
            insert(WorkEmailCode)
            .values(mentor_id=mentor.id, **values)
            .on_conflict_do_update(index_elements=["mentor_id"], set_=values)
        )
        await get_core_client().send_email(
            to=request.corporate_email.strip(),
            subject="کد تأیید ایمیل کاری در تجربه | Your Tajrobe code",
            body=f"کد شما: {code}\nتا ۱۰ دقیقه معتبر است.\n\nYour code: {code}\nIt works for 10 minutes.",
            key=f"tajrobe:work-email:{uuid.uuid4()}",
        )
        await self.db.commit()  # only after Core took the message
        return VerifyEmailResponse(status="pending", domain=domain)

    async def confirm_email_verification(
        self, mentor: MentorProfile, request: ConfirmEmailRequest
    ) -> ConfirmEmailResponse:
        domain, email_hash = (
            extract_domain(request.corporate_email),
            hash_email(request.corporate_email),
        )
        row = await self.db.get(
            WorkEmailCode, mentor.id, with_for_update=True, populate_existing=True
        )
        if row is None or row.email_hash != email_hash or row.expires_at <= datetime.now(UTC):
            raise Problem(400, "code_wrong", "The code is wrong or has expired")
        if row.attempts >= MAX_OTP_ATTEMPTS:
            raise Problem(429, "code_locked", "Too many attempts. Ask for a new code")
        if not secrets.compare_digest(row.code_hash, _hash_code(mentor.id, request.otp.strip())):
            row.attempts += 1
            await self.db.commit()
            raise Problem(400, "code_wrong", "The code is wrong or has expired")
        await self.db.delete(row)
        mentor.verified_work_email = True
        mentor.work_email_domain, mentor.work_email_hash = domain, email_hash
        mentor.updated_at = datetime.now(UTC)
        await self.db.commit()
        return ConfirmEmailResponse(verified=True, domain=domain)
