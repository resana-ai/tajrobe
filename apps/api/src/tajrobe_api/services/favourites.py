"""Favourite mentors: keep one, let one go, see them all."""

import uuid

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.errors import Problem, not_found
from tajrobe_api.models.favourite import FavouriteMentor
from tajrobe_api.models.mentor import MentorProfile

MOST = 100


async def keep(db: AsyncSession, user_id: str, mentor_id: uuid.UUID) -> None:
    mentor = await db.get(MentorProfile, mentor_id)
    if mentor is None or not mentor.is_active:
        raise not_found("Mentor")
    others = await db.scalar(
        select(func.count())
        .select_from(FavouriteMentor)
        .join(MentorProfile, MentorProfile.id == FavouriteMentor.mentor_id)
        .where(
            FavouriteMentor.user_id == user_id,
            FavouriteMentor.mentor_id != mentor_id,
            MentorProfile.is_active,
        )
    )
    if (others or 0) >= MOST:
        raise Problem(409, "favourites_limit", f"You have {MOST} favourites. Remove one first")
    await db.execute(
        insert(FavouriteMentor)
        .values(user_id=user_id, mentor_id=mentor_id, created_at=func.now())
        .on_conflict_do_nothing()
    )
    await db.commit()


async def let_go(db: AsyncSession, user_id: str, mentor_id: uuid.UUID) -> None:
    await db.execute(
        delete(FavouriteMentor).where(
            FavouriteMentor.user_id == user_id, FavouriteMentor.mentor_id == mentor_id
        )
    )
    await db.commit()
