"""Rules about two people: nobody books themself, and a block stops both sides."""

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.errors import Problem, not_found
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.safety import UserBlock
from tajrobe_api.services.core_client import get_core_client


async def may_contact(session: AsyncSession, user_id: str, mentor: MentorProfile | None) -> None:
    if mentor is None or not mentor.is_active:
        raise not_found("Mentor")
    if mentor.user_id == user_id:
        raise Problem(409, "own_profile", "You cannot book or ask yourself")
    blocked = await session.scalar(
        select(UserBlock).where(
            or_(
                and_(UserBlock.blocker_id == user_id, UserBlock.blocked_id == mentor.user_id),
                and_(UserBlock.blocker_id == mentor.user_id, UserBlock.blocked_id == user_id),
            )
        )
    )
    if blocked is not None:
        raise not_found("Mentor")  # do not reveal who blocked whom


async def own_workspace(user_id: str, org_id: str | None) -> str | None:
    """The workspace comes from a request header, and its plan, AI use and money follow it: only one
    the person belongs to is accepted."""
    if org_id is None:
        return None
    person = await get_core_client().user(user_id)
    if org_id not in {o["id"] for o in person.get("orgs") or []}:
        raise Problem(403, "not_your_workspace", "You do not belong to this workspace")
    return org_id
