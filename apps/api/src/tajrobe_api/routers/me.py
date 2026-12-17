"""The signed-in person: who they are, where they work and what they may do here."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.database import get_db
from tajrobe_api.errors import Problem
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.security.auth import CalendarRead
from tajrobe_api.security.core_auth import CurrentPrincipal
from tajrobe_api.services.calendar_feed import (
    CalendarFeedService,
    is_person_token,
    person_feed_url,
)
from tajrobe_api.services.core_client import get_core_client

router = APIRouter(tags=["Account"])


class Workspace(BaseModel):
    id: str
    name: str


class MeResponse(BaseModel):
    id: str
    name: str
    org_id: str | None  # the workspace that pays: the selected one, else their first
    orgs: list[Workspace]
    is_mentor: bool
    is_staff: bool


@router.get("/v1/me")
async def get_me(
    principal: CurrentPrincipal, db: Annotated[AsyncSession, Depends(get_db)]
) -> MeResponse:
    user = await get_core_client().user(principal.sub)
    orgs = [Workspace(id=o["id"], name=o["name"]) for o in user.get("orgs") or []]
    chosen = principal.org_id if any(o.id == principal.org_id for o in orgs) else None
    mentor = await db.scalar(select(MentorProfile.id).where(MentorProfile.user_id == principal.sub))
    return MeResponse(
        id=principal.sub,
        name=user.get("name") or principal.name or "",
        org_id=chosen or (orgs[0].id if orgs else None),
        orgs=orgs,
        is_mentor=mentor is not None,
        is_staff=(
            "tajrobe.ops:write" in principal.scopes
            and principal.is_human
            and await get_core_client().staff_permitted(
                principal.token, principal.sub, "tajrobe.ops:write"
            )
        ),
    )


class CalendarLink(BaseModel):
    url: str | None  # none until the server has a feed secret


@router.get("/v1/me/calendar")
async def get_my_calendar_link(user: CalendarRead, response: Response) -> CalendarLink:
    """A private link to all of this person's sessions, for a calendar app to follow."""
    response.headers["Cache-Control"] = "private, no-store"
    return CalendarLink(url=person_feed_url(user.user_id))


@router.get(
    "/v1/me/calendar.ics",
    response_class=Response,
    responses={200: {"content": {"text/calendar": {"schema": {"type": "string"}}}}},
)
async def download_my_calendar(user: CalendarRead, db: Annotated[AsyncSession, Depends(get_db)]) -> Response:
    """A single iCalendar snapshot of my sessions, including when subscriptions are disabled."""
    return Response(
        content=await CalendarFeedService(db).person(user.user_id),
        media_type="text/calendar; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="tajrobe.ics"',
            "Cache-Control": "private, no-store",
        },
    )


@router.get("/v1/calendar.ics")
async def follow_calendar(
    db: Annotated[AsyncSession, Depends(get_db)],
    person: Annotated[str, Query(max_length=64)],
    token: Annotated[str, Query(max_length=80)],
) -> Response:
    """What a calendar app reads. The link itself is the key."""
    if not is_person_token(person, token):
        raise Problem(403, "bad_calendar_link", "This calendar link is not valid")
    return Response(
        content=await CalendarFeedService(db).person(person),
        media_type="text/calendar; charset=utf-8",
        headers={
            "Content-Disposition": 'inline; filename="tajrobe.ics"',
            "Cache-Control": "private, no-store",
        },
    )
