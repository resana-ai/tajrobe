"""Tajrobe's MCP tools. Core's gateway publishes them as ``tajrobe.<tool>``.

The tools here join several steps of a page; every other action of the pages comes from ``actions.py``. Each does what the REST route does, as the signed-in person. ``book_session`` and ``ask_question`` are
outward: an agent gets ``pending_approval`` until a person agrees in Resana.
"""

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, date, datetime, timedelta
from typing import Annotated, Any, Literal

from fastapi import HTTPException
from pydantic import Field
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from starlette.types import ASGIApp
from tajrobe_api.config import settings
from tajrobe_api.errors import not_found
from tajrobe_api.mcp.actions import add_actions, shown_of
from tajrobe_api.mcp.auth import caller, may, outward_gate, person_calling, sent
from tajrobe_api.mcp.money import Toman, entered, in_words
from tajrobe_api.mcp.once import OnceServer
from tajrobe_api.models.offering import Offering
from tajrobe_api.schemas.booking import CreateBookingRequest, CreateHoldRequest
from tajrobe_api.services import record_search
from tajrobe_api.services.availability_engine import get_timezone_info
from tajrobe_api.services.booking_service import BookingService
from tajrobe_api.services.core_client import CoreError
from tajrobe_api.services.hold_service import HoldService
from tajrobe_api.services.mentor_service import MentorService
from tajrobe_api.services.question_service import QuestionService

from mcp.server.mcpserver import Context, MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings

# what the workspace search looks through, and the right each kind needs
SEARCHED = {
    "session": "tajrobe.bookings:read",
    "question": "tajrobe.questions:read",
    "mentor": "tajrobe.mentors:read",
}


def _link(path: str) -> str:
    return f"{settings.public_url.rstrip('/')}{path}"


async def _session_offering(db: AsyncSession, offering_id: str) -> Offering:
    offering = await db.get(Offering, _uuid(offering_id))
    if offering is None or not offering.is_active:
        raise not_found("Offering")
    return offering


async def _open_times(db: AsyncSession, offering: Offering, timezone: str) -> list[datetime]:
    """Every open start of the coming 60 days, in the person's time zone."""
    zone = get_timezone_info(timezone)
    slots = await MentorService(db).open_slots(
        offering.mentor_id, timezone, 60, offering.duration_minutes
    )
    return [datetime.fromisoformat(s.start_utc).astimezone(zone) for s in slots]


def build_mcp(factory: async_sessionmaker[AsyncSession]) -> tuple[MCPServer[Any], ASGIApp]:
    server: MCPServer[Any] = OnceServer(
        "tajrobe",
        version="1.0.0",
        instructions=(
            "Tajrobe connects people with mentors who have done the job. When the person named a time, call "
            "book_session with it: it checks the time itself. Otherwise offer real open times from "
            "get_mentor_slots; never invent one. Paid items answer with a payment link "
            "that the person opens themselves. status needs_person means nothing was done: give the person the link."
        ),
    )

    @asynccontextmanager
    async def database() -> AsyncIterator[AsyncSession]:
        try:
            async with factory() as session:
                yield session
        except HTTPException as exc:
            raise ToolError(f"{getattr(exc, 'code', 'refused')}: {exc.detail}") from exc
        except CoreError as exc:
            raise ToolError(f"unavailable: {exc.detail}") from exc

    @server.tool()
    async def find_mentors(
        ctx: Context,
        query: str = "",
        skill: str = "",
        language: str = "",
        max_price_toman: Toman | None = None,
        verified_only: bool = False,
        min_years: int | None = None,
        sort: Literal["best", "price", "experience", "rating"] = "best",
        limit: int = 5,
        skip: int = 0,
    ) -> dict[str, Any]:
        """Find mentors by role, topic or skill. Language is fa or en. Prices are in toman.

        verified_only keeps those with a confirmed work email; sort orders all who fit.
        """
        await caller(ctx, "tajrobe.mentors:read")
        async with database() as db:
            service = MentorService(db)
            found = await service.search_mentors(
                query=query or None,
                skill=skill or None,
                language=language or None,
                max_price=max_price_toman,
                verified=verified_only,
                min_years=min_years,
                sort=sort,
                limit=max(1, min(limit, 10)),
                cursor=str(max(0, skip)),
            )
            mentors = []
            for item in found.items:
                profile = await service.get_mentor_by_id(item.id)
                offerings = profile.offerings if profile else []
                mentors.append(
                    {
                        "mentor_id": str(item.id),
                        "name": item.display_name,
                        "headline": item.headline,
                        "company": item.company_display,
                        "work_email_verified": item.verified_work_email,
                        "skills": item.skills,
                        "rating": item.rating,
                        "reviews": item.reviews_count,
                        "sessions": item.total_sessions,
                        "next_open_time": item.nearest_slot_utc,
                        "offerings": [
                            {
                                "offering_id": str(o.id),
                                "type": o.offering_type,
                                "title": o.title,
                                "minutes": o.duration_minutes,
                                "price_toman": o.price_toman,
                            }
                            for o in offerings
                        ],
                        "link": _link(f"/mentors/{item.id}"),
                    }
                )
        return {
            **entered({"max_price_toman": max_price_toman}),
            "mentors": mentors,
            **shown_of(found.total, max(0, skip), len(mentors)),
            **(
                {}
                if found.total
                else {
                    "hint": "No mentor has all of these words. Try one word, or nothing to see all."
                }
            ),
        }

    @server.tool()
    async def get_mentor_slots(
        ctx: Context,
        offering_id: str,
        day: date | None = None,
        from_day: date | None = None,
        days: int = 14,
        timezone: str = "Asia/Tehran",
    ) -> dict[str, Any]:
        """The real open times for one session offering, day by day in ``timezone``. ``day`` (YYYY-MM-DD) gives one day
        only; ``from_day`` and ``days`` give a later stretch. Times open at most 60 days ahead."""
        await caller(ctx, "tajrobe.mentors:read")
        async with database() as db:
            offering = await _session_offering(db, offering_id)
            times = await _open_times(db, offering, timezone)
        first = day or from_day or min((t.date() for t in times), default=date.today())
        last = first if day else first + timedelta(days=max(1, min(days, 60)) - 1)
        shown: dict[date, list[datetime]] = {}
        for time in times:
            if first <= time.date() <= last:
                shown.setdefault(time.date(), []).append(time)
        count = 0
        listed = []
        for one, open_then in shown.items():
            count += len(open_then)
            if count > 300 and listed:
                break
            listed.append(
                {
                    "day": one.isoformat(),
                    "weekday": f"{one:%A}",
                    "utc_offset": open_then[0].isoformat()[-6:],
                    "times": [f"{t:%H:%M}" for t in open_then],
                }
            )
        until = date.fromisoformat(str(listed[-1]["day"])) if listed else last
        later = [t.date() for t in times if t.date() > until]
        answer: dict[str, Any] = {
            "offering_id": offering_id,
            "timezone": timezone,
            "minutes": offering.duration_minutes,
            "days": listed,
        }
        if listed:
            answer["how_to_book"] = (
                f"book_session with start as day, time and offset, such as {next(iter(shown.values()))[0].isoformat()}"
            )
        else:
            answer["none_open"] = f"from {first} to {last}"
            before = [t.date() for t in times if t.date() < first]
            answer["nearest_open_days"] = [str(d) for d in before[-1:] + later[:1]]
        if later:
            answer["not_shown"] = {
                "open_times": len(later),
                "from_day": later[0].isoformat(),
                "to_day": later[-1].isoformat(),
            }
        return answer

    @server.tool()
    async def search_records(
        ctx: Context,
        q: Annotated[str, Field(min_length=2, max_length=80)],
        limit: Annotated[int, Field(ge=1, le=20)] = 6,
        cursor: Annotated[str | None, Field(pattern=r"^[0-9]{1,9}$")] = None,
        booking_only: bool = False,
    ) -> dict[str, Any]:
        """Search everything at once by its words: the person's own sessions and questions, and mentors, with the page of
        each. Use booking_only=true for a booking code. An exact_session_id confirms the code in q
        for the matching session on this page. Report that match without another call.
        Pass next_cursor as cursor with the same query to continue. Use find_mentors to filter by price or skill."""
        person = await person_calling(ctx)
        kinds = frozenset(kind for kind, scope in SEARCHED.items() if may(person, scope))
        async with database() as db:
            found = await record_search.search(
                db, person.sub, q, limit, kinds, offset=int(cursor or 0), booking_only=booking_only
            )
        return {
            "total": found["total"],
            **(
                {"exact_session_id": found["exact_session_id"]}
                if "exact_session_id" in found
                else {}
            ),
            **({"next_cursor": found["next_cursor"]} if "next_cursor" in found else {}),
            "items": [{"url": _link(i.pop("path")), **i} for i in found["items"]],
        }

    @server.tool()
    async def list_my_sessions(
        ctx: Context, as_mentor: bool = False, limit: int = 10, skip: int = 0
    ) -> dict[str, Any]:
        """The person's own sessions, newest first."""
        person = await caller(ctx, "tajrobe.bookings:read")
        most, skip = max(1, min(limit, 20)), max(0, skip)
        async with database() as db:
            service, role = BookingService(db), "mentor" if as_mentor else "mentee"
            total = await service.count_for(person.sub, role)
            rows = await service.list_for(person.sub, role, most, skip)
        return {
            **shown_of(total, skip, len(rows)),
            "sessions": [
                {
                    "session_id": str(b.id),
                    "code": b.booking_code,
                    "status": b.status,
                    "title": b.offering_title,
                    "mentor": b.mentor_name,
                    "start": b.start_time_utc.isoformat(),
                    "end": b.end_time_utc.isoformat(),
                    "link": _link(f"/sessions/{b.id}"),
                }
                for b in rows
            ],
        }

    @server.tool()
    async def book_session(
        ctx: Context, offering_id: str, start: datetime, goal: str, answers: list[str] | None = None
    ) -> dict[str, Any]:
        """Book a mentor's session at the time the person named. No search for times is needed first: a time that is not
        open is refused, and the answer names the nearest open ones. ``start`` has its UTC offset, such as
        2027-01-06T13:30+03:30 for Tehran. ``goal`` says what the person wants to cover."""
        person = await caller(ctx, "tajrobe.bookings:write")
        if start.tzinfo is None:
            raise ToolError(
                "invalid: say start with its UTC offset, such as 2027-01-06T13:30+03:30 for Tehran. "
                "Nothing was booked"
            )
        request = CreateHoldRequest(offering_id=_uuid(offering_id), start_time_utc=start)
        if len(goal.strip()) < 10:
            raise ToolError("invalid: say in at least 10 characters what the session is for")
        async with database() as db:
            offering = await _session_offering(db, offering_id)
            times = await _open_times(db, offering, "Asia/Tehran")
            if start not in times:
                near = sorted(sorted(times, key=lambda t: abs(t - start))[:5])
                said = ", ".join(t.isoformat(timespec="minutes") for t in near) or "none"
                raise ToolError(
                    f"slot_unavailable: this time is not open. Nothing was booked. Nearest open times: {said}"
                )
            local = start.astimezone(get_timezone_info("Asia/Tehran"))
            pending = await outward_gate(
                person,
                tool="tajrobe.book_session",
                summary=f"Book “{offering.title}” on {local:%Y-%m-%d} at {local:%H:%M} Tehran time "
                f"({start.astimezone(UTC):%H:%M} UTC, {in_words(offering.price_toman)})",
                arguments=sent(ctx),
            )
            if pending:
                return pending
            hold = await HoldService(db).create_hold(request, person.sub)
            booked = await BookingService(db).create_booking(
                CreateBookingRequest(
                    hold_id=hold.hold_id, pre_session_goal=goal, answers=(answers or [])[:5]
                ),
                person.sub,
                person.org_id,
                person.name,
            )
        return {
            "status": booked.status,
            "session_id": str(booked.booking_id),
            "code": booked.booking_code,
            "payment_link": booked.checkout_url,
            "link": _link(f"/sessions/{booked.booking_id}"),
        }

    @server.tool()
    async def ask_question(ctx: Context, offering_id: str, question: str) -> dict[str, Any]:
        """Send one short question through a mentor's short_question offering."""
        person = await caller(ctx, "tajrobe.questions:write")
        async with database() as db:
            offering = await db.get(Offering, _uuid(offering_id))
            if offering is None or not offering.is_active:
                raise not_found("Offering")
            pending = await outward_gate(
                person,
                tool="tajrobe.ask_question",
                summary=f"Ask “{offering.title}” a question ({in_words(offering.price_toman)})",
                arguments=sent(ctx),
            )
            if pending:
                return pending
            asked = await QuestionService(db).ask(
                user_id=person.sub,
                offering_id=offering.id,
                text=question[:1500],
                org_id=person.org_id,
                name=person.name,
            )
        return {
            "status": "ok",
            "done": "The question is with the mentor. Nothing more to approve.",
            "question_status": asked.status,
            "question_id": str(asked.id),
            "answer_by": asked.deadline_at_utc.isoformat(),
            "payment_link": asked.payment_url,
            "link": _link(f"/questions/{asked.id}"),
        }

    add_actions(server)
    app = server.streamable_http_app(
        streamable_http_path="/",
        stateless_http=True,
        json_response=True,
        transport_security=TransportSecuritySettings(allowed_hosts=settings.mcp_allowed_hosts),
    )
    return server, app


def _uuid(value: str) -> uuid.UUID:
    try:
        return uuid.UUID(value)
    except ValueError as exc:
        raise ToolError("invalid: not an id from Tajrobe") from exc
