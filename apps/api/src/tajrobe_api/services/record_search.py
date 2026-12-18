"""What Core's workspace search finds in Tajrobe: the person's own sessions and questions, and the mentors.

Every row passes the rule of the page it opens. No price, no goal, no question text and no notes leave here.
"""

import uuid
from typing import Any

from sqlalchemy import ColumnElement, Text, and_, func, literal, or_, select, union_all
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.models.booking import SessionBooking
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering
from tajrobe_api.models.question import QuestionThread
from tajrobe_api.services.mentor_service import MentorService
from tajrobe_api.services.text_normalizer import plain, search_expression, sql_spelling


async def search(
    db: AsyncSession,
    user_id: str,
    q: str,
    limit: int,
    kinds: frozenset[str],
    *,
    offset: int = 0,
    booking_only: bool = False,
) -> dict[str, Any]:
    """``total`` counts every match of the kinds the caller may read; the newest own records come first."""
    words = list(dict.fromkeys(plain(q).split()))
    if not any(c.isalnum() for c in q) or not words:
        return {"total": 0, "items": []}
    if booking_only:
        kinds = kinds.intersection({"session"})

    def has(*columns: Any) -> ColumnElement[bool]:
        text = sql_spelling(func.concat_ws(" ", *columns))
        return and_(*(text.contains(word, autoescape=True) for word in words))

    hosted = MentorProfile.user_id == user_id
    # Resolve the optional profile before the private query. Otherwise even users
    # with no profile can trigger a scan of every mentor's bookings. Recheck
    # ownership in that query too, in case the profile changed in the meantime.
    mentor_id = (
        await db.scalar(select(MentorProfile.id).where(hosted))
        if kinds.intersection({"session", "question"})
        else None
    )
    own: list[Any] = []  # each names its columns itself, as it may be the only one
    if "session" in kinds:
        code_match = func.lower(SessionBooking.booking_code) == q.strip().lower()
        own.append(
            select(
                SessionBooking.id.label("id"),
                literal("session", Text).label("kind"),
                Offering.title.label("title"),
                MentorProfile.display_name.label("mentor"),
                func.coalesce(SessionBooking.mentee_name, "").label("mentee"),
                hosted.label("hosted"),
                SessionBooking.start_time_utc.label("at"),
                code_match.label("exact_code"),
            )
            .join(MentorProfile, MentorProfile.id == SessionBooking.mentor_id)
            .join(Offering, Offering.id == SessionBooking.offering_id)
            .where(
                or_(
                    and_(
                        SessionBooking.mentee_id == user_id,
                        code_match
                        if booking_only
                        else has(
                            Offering.title, MentorProfile.display_name, SessionBooking.booking_code
                        ),
                    ),
                    and_(
                        SessionBooking.mentor_id == mentor_id if mentor_id else False,
                        hosted,
                        SessionBooking.status.not_in(["awaiting_payment", "expired"]),
                        code_match
                        if booking_only
                        else has(
                            Offering.title, SessionBooking.mentee_name, SessionBooking.booking_code
                        ),
                    ),
                )
            )
        )
    if "question" in kinds:
        own.append(
            select(
                QuestionThread.id.label("id"),
                literal("question", Text).label("kind"),
                Offering.title.label("title"),
                MentorProfile.display_name.label("mentor"),
                func.coalesce(QuestionThread.mentee_name, "").label("mentee"),
                hosted.label("hosted"),
                QuestionThread.created_at.label("at"),
                literal(False).label("exact_code"),
            )
            .join(MentorProfile, MentorProfile.id == QuestionThread.mentor_id)
            .join(Offering, Offering.id == QuestionThread.offering_id)
            .where(
                or_(
                    and_(
                        QuestionThread.mentee_id == user_id,
                        has(
                            Offering.title,
                            MentorProfile.display_name,
                            QuestionThread.question_text,
                            QuestionThread.question_transcript,
                            QuestionThread.answer_text,
                        ),
                    ),
                    and_(
                        QuestionThread.mentor_id == mentor_id if mentor_id else False,
                        hosted,
                        QuestionThread.status.not_in(["awaiting_payment", "unpaid"]),
                        has(
                            Offering.title,
                            QuestionThread.mentee_name,
                            QuestionThread.question_text,
                            QuestionThread.question_transcript,
                            QuestionThread.answer_text,
                        ),
                    ),
                )
            )
        )
    total, items = 0, []
    exact: dict[str, str] = {}
    if own:
        # Materialize matches once. Even a page entirely in the mentor directory needs
        # the count of private matches to translate its cursor into a directory offset.
        found = union_all(*own).cte("own_matches")
        count = select(func.count().label("total")).select_from(found).subquery()
        page = (
            select(found)
            .order_by(found.c.exact_code.desc(), found.c.at.desc(), found.c.id, found.c.kind)
            .offset(offset)
            .limit(limit)
            .subquery()
        )
        result = await db.execute(
            select(page, count.c.total)
            .select_from(count.outerjoin(page, literal(True)))
            .order_by(page.c.exact_code.desc(), page.c.at.desc(), page.c.id, page.c.kind)
        )
        rows = result.all()
        total = rows[0].total
        # A booking code is not an access credential. Only confirm a code the
        # person already supplied, against their own visible page. Never echo it.
        if exact_id := next((r.id for r in rows if r.exact_code), None):
            exact = {"exact_session_id": str(exact_id)}
        items = [
            _item(r.id, r.kind, r.title, r.mentee if r.hosted else r.mentor, f"/{r.kind}s/{r.id}")
            for r in rows
            if r.id is not None
        ]
    if "mentor" in kinds and search_expression(q):
        # The combined result puts the person's own records before the public directory.
        mentors = await MentorService(db).search_mentors(
            q, cursor=str(max(0, offset - total)), limit=max(1, limit - len(items)), times=False
        )
        total += mentors.total
        items += [
            _item(m.id, "mentor", m.display_name, m.headline, f"/mentors/{m.id}")
            for m in mentors.items[: limit - len(items)]
        ]
    end = offset + len(items)
    more = {"next_cursor": str(end)} if items and end < total else {}
    return {"total": total, "items": items, **more, **exact}


def _item(id_: uuid.UUID, kind: str, title: str, note: str, path: str) -> dict[str, Any]:
    return {"id": str(id_), "kind": kind, "title": title, "note": note, "path": path}
