"""Who is calling Tajrobe, and which bookings they may touch."""

import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Annotated, Literal

from fastapi import Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.models.booking import SessionBooking
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.security.core_auth import (
    CurrentPrincipal,
    Principal,
    bearer,
    require_person,
    verify,
)
from tajrobe_api.services.core_client import get_core_client

Role = Literal["mentee", "mentor"]


@dataclass(frozen=True)
class AuthUser:
    user_id: str
    email: str | None = None
    display_name: str | None = None
    agent: str | None = None
    org_id: str | None = None

    @classmethod
    def of(cls, principal: Principal) -> AuthUser:
        return cls(
            principal.sub, principal.email, principal.name, principal.agent, principal.org_id
        )


def signed_in(scope: str, *, human_only: bool = False) -> Callable[..., Awaitable[AuthUser]]:
    """A person with this scope. Money, safety and account actions are ``human_only``."""
    check = require_person(scope, human_only=human_only)

    async def dependency(principal: CurrentPrincipal) -> AuthUser:
        authorized = await check(principal)
        if scope.startswith("tajrobe.ops:") and not await get_core_client().staff_permitted(
            principal.token, principal.sub, scope
        ):
            raise HTTPException(403, "Staff access is no longer active")
        return AuthUser.of(authorized)

    dependency.scope = scope  # type: ignore[attr-defined]  # mcp/actions.py asks for the same one
    return dependency


async def booking_for(
    db: AsyncSession, booking_id: uuid.UUID, user: AuthUser, *roles: Role
) -> tuple[SessionBooking, Role]:
    """The booking and the caller's side of it. Outsiders get the same 404 as a missing booking."""
    booking = await db.get(SessionBooking, booking_id)
    role: Role | None = None
    if booking is not None:
        if booking.mentee_id == user.user_id:
            role = "mentee"
        else:
            mentor = await db.get(MentorProfile, booking.mentor_id)
            if mentor is not None and mentor.user_id == user.user_id:
                role = "mentor"
    if booking is None or role is None:
        raise HTTPException(404, "Booking not found")
    if roles and role not in roles:
        raise HTTPException(403, f"Only the {roles[0]} can do this")
    return booking, role


BookingsRead = Annotated[AuthUser, Depends(signed_in("tajrobe.bookings:read"))]
CalendarRead = Annotated[AuthUser, Depends(signed_in("tajrobe.bookings:read", human_only=True))]
BookingsWrite = Annotated[AuthUser, Depends(signed_in("tajrobe.bookings:write", human_only=True))]
QuestionsRead = Annotated[AuthUser, Depends(signed_in("tajrobe.questions:read"))]
QuestionsWrite = Annotated[AuthUser, Depends(signed_in("tajrobe.questions:write", human_only=True))]
SessionsRead = Annotated[AuthUser, Depends(signed_in("tajrobe.sessions:read"))]
SessionsWrite = Annotated[AuthUser, Depends(signed_in("tajrobe.sessions:write", human_only=True))]
ReviewsWrite = Annotated[AuthUser, Depends(signed_in("tajrobe.reviews:write", human_only=True))]
SafetyWrite = Annotated[AuthUser, Depends(signed_in("tajrobe.safety:write", human_only=True))]


async def _maybe(
    creds: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    x_resana_org: Annotated[str | None, Header()] = None,
) -> AuthUser | None:
    """For public pages that offer a little more to a signed-in person. A bad token is still a 401."""
    if creds is None:
        return None
    return AuthUser.of(await verify(creds.credentials, x_resana_org))


MaybeSignedIn = Annotated[AuthUser | None, Depends(_maybe)]
OpsRead = Annotated[AuthUser, Depends(signed_in("tajrobe.ops:read", human_only=True))]
OpsWrite = Annotated[AuthUser, Depends(signed_in("tajrobe.ops:write", human_only=True))]
MentorRead = Annotated[AuthUser, Depends(signed_in("tajrobe.mentor:read"))]
MentorCalendarRead = Annotated[AuthUser, Depends(signed_in("tajrobe.mentor:read", human_only=True))]
MentorWrite = Annotated[AuthUser, Depends(signed_in("tajrobe.mentor:write", human_only=True))]
