"""Mentor service for search, filtering, ranking, and availability calculation."""

import uuid
from collections.abc import Iterable
from typing import Any, Literal

from sqlalchemy import Row, cast, func, or_, select
from sqlalchemy.dialects.postgresql import TSQUERY
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from tajrobe_api.errors import not_found
from tajrobe_api.models.availability import AvailabilityRule
from tajrobe_api.models.favourite import FavouriteMentor
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering
from tajrobe_api.models.review import Review
from tajrobe_api.schemas.mentor import (
    MentorDetailResponse,
    MentorListResponse,
    MentorSummary,
    OfferingItem,
    TimeSlot,
)
from tajrobe_api.services.availability_engine import AvailabilityEngine
from tajrobe_api.services.text_normalizer import search_expression

type Sort = Literal["best", "price", "experience", "rating"]


def calculate_bayesian_rating(
    ratings: list[float],
    prior_m: float = 5.0,
    prior_c: int = 5,
) -> float:
    """Calculate Bayesian weighted score: (C*m + sum(ratings)) / (C + n)."""
    n = len(ratings)
    if n == 0:
        return prior_m
    score = (prior_c * prior_m + sum(ratings)) / (prior_c + n)
    return round(score, 2)


def calculate_discovery_score(
    bayesian_rating: float,
    completed_sessions: int,
    has_verified_email: bool,
    has_open_slots: bool,
    cancelled_sessions: int = 0,
) -> float:
    """Calculates organic discovery score: (fit × credibility × availability) with cold-start boost."""
    # Credibility component (1.0 to 5.0 normalized to 0.2 to 1.0)
    credibility = (bayesian_rating / 5.0) * (1.15 if has_verified_email else 1.0)

    # Sessions the mentor called off or missed count against them, in proportion
    if cancelled_sessions:
        credibility *= 1 - cancelled_sessions / (2 * (completed_sessions + cancelled_sessions))

    # New mentor rotation boost: mentors with < 5 completed sessions get boosted exposure
    if completed_sessions < 5:
        credibility *= 1.25

    availability = 1.0 if has_open_slots else 0.5
    return credibility * availability


class MentorService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ratings(self, ids: Iterable[uuid.UUID]) -> dict[uuid.UUID, tuple[float, int]]:
        """What people really gave: the average of the published reviews, and how many there are. The weighted
        ``rating_bayesian`` only orders the list; it starts at 5 and is never shown as a rating."""
        rows = await self.session.execute(
            select(Review.mentor_id, func.avg(Review.rating), func.count())
            .where(Review.mentor_id.in_(list(ids)), Review.is_published)
            .group_by(Review.mentor_id)
        )
        return {mentor: (round(float(mean), 1), count) for mentor, mean, count in rows}

    async def search_mentors(
        self,
        query: str | None = None,
        role: str | None = None,
        skill: str | None = None,
        language: str | None = None,
        max_price: int | None = None,
        free_only: bool = False,
        verified: bool = False,
        min_years: int | None = None,
        sort: Sort = "best",
        cursor: str | None = None,
        limit: int = 20,
        *,
        any_word: bool = False,
        times: bool = True,
        favourites_of: str | None = None,
    ) -> MentorListResponse:
        """Every mentor who fits, over all pages. ``any_word`` finds those with at least one of the words."""
        offered = select(Offering.id).where(
            Offering.mentor_id == MentorProfile.id, Offering.is_active
        )
        price = func.coalesce(
            select(func.min(Offering.price_toman))
            .where(Offering.mentor_id == MentorProfile.id, Offering.is_active)
            .scalar_subquery(),
            0,
        )
        hours = (
            select(AvailabilityRule.id)
            .where(AvailabilityRule.mentor_id == MentorProfile.id)
            .exists()
        )
        stmt = select(
            MentorProfile.id,
            MentorProfile.rating_bayesian,
            MentorProfile.total_sessions_completed,
            MentorProfile.verified_work_email,
            MentorProfile.cancelled_sessions,
            MentorProfile.years_experience,
            price.label("price"),
            hours.label("hours"),
        ).where(MentorProfile.is_active)
        if favourites_of is None:
            stmt = stmt.where(~MentorProfile.vacation_mode)
        else:  # a favourite who is away stays in the list
            stmt = stmt.join(FavouriteMentor, FavouriteMentor.mentor_id == MentorProfile.id).where(
                FavouriteMentor.user_id == favourites_of
            )
        for words, column in ((query, "search_words"), (skill, "skill_words")):
            if wanted := search_expression(words or "", any_word=any_word):
                found_by = func.array_to_tsvector(getattr(MentorProfile, column))
                stmt = stmt.where(found_by.op("@@")(cast(wanted, TSQUERY)))
        if role:
            stmt = stmt.where(
                func.lower(MentorProfile.headline).contains(role.lower(), autoescape=True)
            )
        if free_only:
            stmt = stmt.where(
                offered.where(or_(Offering.is_free, Offering.price_toman == 0)).exists()
            )
        if max_price is not None:
            stmt = stmt.where(price <= max_price)
        if language:
            spoken = offered.where(Offering.language.in_((language, "both")))
            stmt = stmt.where(or_(spoken.exists(), ~offered.exists()))
        if verified:
            stmt = stmt.where(MentorProfile.verified_work_email)
        if min_years:
            stmt = stmt.where(MentorProfile.years_experience >= min_years)
        found = list((await self.session.execute(stmt)).all())
        rated = await self.ratings(row.id for row in found) if sort == "rating" else {}

        def place(row: Row[Any]) -> tuple[float, ...]:
            best = -calculate_discovery_score(
                bayesian_rating=row.rating_bayesian,
                completed_sessions=row.total_sessions_completed,
                has_verified_email=row.verified_work_email,
                has_open_slots=row.hours,
                cancelled_sessions=row.cancelled_sessions,
            )
            if sort == "price":
                return (row.price, best)
            if sort == "experience":
                return (-row.years_experience, best)
            if sort == "rating":
                mean, count = rated.get(row.id, (0.0, 0))
                return (-mean, -count, best)
            return (best,)

        found.sort(key=lambda row: (place(row), str(row.id)))
        start = int(cursor) if cursor and cursor.isdecimal() else 0
        chosen = found[start : start + limit]
        ids = [row.id for row in chosen]
        rated = await self.ratings(ids)
        mentors = {
            m.id: m
            for m in await self.session.scalars(
                select(MentorProfile)
                .where(MentorProfile.id.in_(ids))
                .options(selectinload(MentorProfile.offerings))
            )
        }
        items = []
        for row in chosen:
            m = mentors[row.id]
            rating, reviews_count = rated.get(m.id, (None, 0))
            items.append(
                MentorSummary(
                    id=m.id,
                    display_name=m.display_name,
                    headline=m.headline,
                    company_display=m.company_display or m.industry,
                    rating=rating,
                    reviews_count=reviews_count,
                    total_sessions=m.total_sessions_completed,
                    years_experience=m.years_experience,
                    starting_price_toman=row.price,
                    is_new=(m.total_sessions_completed < 5),
                    skills=m.skills or [],
                    verified_work_email=m.verified_work_email,
                )
            )
        if times:
            await self.add_next_times(items)
        more = start + limit < len(found)
        return MentorListResponse(
            items=items, total=len(found), next_cursor=str(start + limit) if more else None
        )

    async def add_next_times(self, items: Iterable[MentorSummary]) -> None:
        """The next open time of each, for the few that are shown."""
        engine = AvailabilityEngine(self.session)
        by_id = {item.id: item for item in items}
        for mentor in await self.session.scalars(
            select(MentorProfile)
            .where(MentorProfile.id.in_(list(by_id)), MentorProfile.availability_rules.any())
            .options(selectinload(MentorProfile.offerings))
        ):
            lengths = [
                o.duration_minutes
                for o in mentor.offerings
                if o.is_active and o.offering_type == "session_1on1"
            ]
            if lengths:
                slots = await engine.generate_open_slots(mentor, slot_duration_minutes=min(lengths))
                by_id[mentor.id].nearest_slot_utc = slots[0].start_utc if slots else None

    async def get_mentor_by_id(self, mentor_id: uuid.UUID) -> MentorDetailResponse | None:
        """Fetch mentor full profile and active offerings."""
        stmt = (
            select(MentorProfile)
            .where(MentorProfile.id == mentor_id)
            .options(selectinload(MentorProfile.offerings))
        )
        res = await self.session.execute(stmt)
        m = res.scalar_one_or_none()
        if not m or not m.is_active:
            return None

        offering_items = [
            OfferingItem(
                id=o.id,
                offering_type=o.offering_type,
                title=o.title,
                description=o.description,
                duration_minutes=o.duration_minutes,
                price_toman=o.price_toman,
                is_free=o.is_free,
                language=o.language,
                intake_questions=o.intake_questions or [],
            )
            for o in m.offerings
            if o.is_active
        ]

        rating, reviews_count = (await self.ratings([m.id])).get(m.id, (None, 0))
        return MentorDetailResponse(
            id=m.id,
            display_name=m.display_name,
            headline=m.headline,
            bio=m.bio,
            industry=m.industry,
            company_display=m.company_display,
            verified_work_email=m.verified_work_email,
            rating=rating,
            reviews_count=reviews_count,
            total_sessions=m.total_sessions_completed,
            timezone=m.timezone,
            skills=m.skills or [],
            offerings=offering_items,
        )

    async def open_slots(
        self, mentor_id: uuid.UUID, viewer_tz: str, days_ahead: int, minutes: int
    ) -> list[TimeSlot]:
        mentor = await self.session.get(MentorProfile, mentor_id)
        if mentor is None or not mentor.is_active:
            raise not_found("Mentor")
        return await AvailabilityEngine(self.session).generate_open_slots(
            mentor, viewer_tz, days_ahead, minutes
        )

    async def reviews(self, mentor_id: uuid.UUID, limit: int = 20, offset: int = 0) -> list[Review]:
        rows = await self.session.scalars(
            select(Review)
            .where(Review.mentor_id == mentor_id, Review.is_published, Review.review_text != "")
            .order_by(Review.created_at.desc(), Review.id)
            .limit(limit)
            .offset(offset)
        )
        return list(rows.all())
