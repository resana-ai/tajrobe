"""Every action of the pages, for the assistant. One line here gives one MCP tool.

A tool calls the page's own REST route in this process with the caller's own token, so permissions, validation,
limits and records are the same code. ``READ`` and ``WRITE`` act, after the policy of Core for agents; ``OUTWARD``
(another person sees it, or it may cost money) waits for a yes; ``CRITICAL`` never acts: it answers with the page
where the person presses the button. ``COVERED`` and ``NO_TOOL`` name the other routes, and a test compares the
three lists with the API. docs/agent-actions.md is printed from here by ``python -m tajrobe_api.mcp.actions``.
"""

import inspect
import json
import re
import typing
from collections.abc import Awaitable, Callable, Iterator
from dataclasses import dataclass
from typing import Annotated, Any, Literal

import httpx
from fastapi import HTTPException, Response
from fastapi.params import Depends as DependsMarker
from fastapi.params import Query as QueryMarker
from fastapi.routing import APIRoute
from pydantic import BaseModel, Field
from pydantic_core import PydanticUndefined, to_jsonable_python
from tajrobe_api.config import settings
from tajrobe_api.mcp.address import address
from tajrobe_api.mcp.auth import caller, outward_gate, person_calling, sent
from tajrobe_api.mcp.money import Toman, entered, in_words
from tajrobe_api.routers import (
    availability,
    bookings,
    me,
    mentor_dashboard,
    mentors,
    office_hours,
    questions,
    trust,
)
from tajrobe_api.security.core_auth import passed_the_gate

from mcp.server.mcpserver import Context, MCPServer
from mcp.server.mcpserver.exceptions import ToolError

Kind = Literal["read", "write", "outward", "critical"]
ROWS = 20

# what the routes call a thing, and what a person (and list_my_sessions) calls it
NAMES = {"booking_id": "session_id", "office_hour_id": "group_session_id", "id_": "item_id"}
# never in an answer: addresses that are keys, and bank accounts
SECRET = frozenset({"calendar_feed_url", "sheba_payee_id", "sheba_number"})
BANK = ("sheba_payee_id",)


@dataclass(frozen=True)
class Action:
    name: str
    kind: Kind
    route: str
    page: str  # the page that shows the result, with the tool's own argument names
    text: str  # the first sentence says the action in the words people use: Core finds a tool by it
    undo: str | None = None
    whole: tuple[str, ...] = ()  # the route replaces these, so the caller must send them
    without: tuple[str, ...] = ()  # fields only the page may change


SESSION = "/sessions/{session_id}"
GROUP = "/office-hours/{group_session_id}"

ACTIONS = (
    # people looking for a mentor
    Action("get_mentor", "read", "GET /v1/mentors/{mentor_id}", "/mentors/{mentor_id}", "Read a mentor's profile, offerings and prices."),
    Action("match_mentors", "read", "POST /v1/mentors/guided-match", "/mentors", "Suggest the five mentors that fit a goal, skill and budget best, with the reasons; found says how many fit, and find_mentors lists them all."),
    Action("get_mentor_reviews", "read", "GET /v1/mentors/{mentor_id}/reviews", "/mentors/{mentor_id}", "Read the reviews other people wrote about a mentor."),
    Action("wait_for_mentor", "write", "PUT /v1/mentors/{mentor_id}/waiting", "/mentors/{mentor_id}", "Join a mentor's waiting list: one notice when they have open times again.", undo="stop_waiting_for_mentor"),
    Action("stop_waiting_for_mentor", "write", "DELETE /v1/mentors/{mentor_id}/waiting", "/mentors/{mentor_id}", "Leave a mentor's waiting list.", undo="wait_for_mentor"),
    Action("is_waiting_for_mentor", "read", "GET /v1/mentors/{mentor_id}/waiting", "/mentors/{mentor_id}", "Check whether the person is on a mentor's waiting list."),
    # one-to-one sessions
    Action("get_session", "read", "GET /v1/bookings/{booking_id}", SESSION, "Read one session: time, state, goal, preparation, meeting link and proposed new times."),
    Action("cancel_session", "outward", "POST /v1/bookings/{booking_id}/cancel", SESSION, "Cancel a booked session. The other person is told; the refund follows the cancellation rules on the page."),
    Action("propose_session_times", "outward", "POST /v1/bookings/{booking_id}/propose-reschedule", SESSION, "Reschedule a session: the mentor proposes new times to the mentee."),
    Action("accept_session_time", "outward", "POST /v1/bookings/{booking_id}/accept-reschedule", SESSION, "Accept one of the new times the mentor proposed and move the session to it. The index counts from 0."),
    Action("decline_session_times", "outward", "POST /v1/bookings/{booking_id}/decline-reschedule", SESSION, "Decline all proposed new times. This cancels the session with a full refund."),
    Action("report_connection_problem", "outward", "POST /v1/bookings/{booking_id}/connection-problem", SESSION, "Say that the call did not work and move the session to a new time."),
    Action("suggest_session_questions", "read", "POST /v1/bookings/{booking_id}/preparation/draft", SESSION, "Draft questions to ask in a session with AI, from its goal. Nothing is saved."),
    Action("prepare_session", "outward", "PUT /v1/bookings/{booking_id}/preparation", SESSION, "Prepare for a session: save the situation and the questions the mentor reads before it. It replaces the earlier preparation, so read get_session first and send both parts.", undo="prepare_session with the earlier text", whole=("situation", "questions")),
    Action("set_session_meeting_link", "outward", "PUT /v1/bookings/{booking_id}/meeting-link", SESSION, "Set the video call link of a session, as its mentor.", undo="set_session_meeting_link with the earlier link"),
    Action("join_session", "critical", "POST /v1/bookings/{booking_id}/join", SESSION, "Join a session's video call. The person opens it themselves, because opening it counts as being there."),
    Action("complete_session", "critical", "POST /v1/bookings/{booking_id}/complete", SESSION, "Mark a session as done. This starts the mentor's payment, so the person presses the button."),
    Action("report_no_show", "critical", "POST /v1/bookings/{booking_id}/no-show", SESSION, "Say that the other person did not come to a session. Money depends on it, so the person presses the button."),
    Action("get_session_attendance", "read", "GET /v1/bookings/{booking_id}/attendance", SESSION, "See who joined a session and when."),
    Action("get_session_notes", "read", "GET /v1/bookings/{booking_id}/notes", SESSION, "Read the notes and to-do list of a finished session."),
    Action("draft_session_notes", "read", "POST /v1/bookings/{booking_id}/notes/draft", SESSION, "Draft session notes and a to-do list with AI from raw notes, as the mentor. Nothing is saved."),
    Action("save_session_notes", "outward", "POST /v1/bookings/{booking_id}/notes", SESSION, "Save the notes and to-do list of a session, as its mentor. The mentee reads them.", undo="save_session_notes with the earlier text"),
    Action("check_session_task", "write", "PATCH /v1/bookings/{booking_id}/notes/action-items", SESSION, "Tick or untick one to-do item from a session's notes.", undo="check_session_task with the opposite value"),
    Action("get_session_review", "read", "GET /v1/bookings/{booking_id}/review", SESSION, "Read the review of a session."),
    Action("review_session", "outward", "POST /v1/bookings/{booking_id}/review", SESSION, "Rate a session and review its mentor. The review becomes public."),
    # problems
    Action("open_session_dispute", "outward", "POST /v1/bookings/{booking_id}/dispute", SESSION, "Complain about a finished session and ask Resana staff to decide; the payment stops until then."),
    Action("list_session_disputes", "read", "GET /v1/bookings/{booking_id}/disputes", SESSION, "See the complaints about a session and what staff decided."),
    Action("report_person", "outward", "POST /v1/reports", "/account", "Report a mentor or the other person in a session to Resana staff, and block them."),
    Action("unblock_mentor", "write", "DELETE /v1/blocks/{mentor_id}", "/mentors/{mentor_id}", "Unblock a mentor the person blocked before."),
    # short questions
    Action("list_my_questions", "read", "GET /v1/questions", "/questions", "List the short questions the person asked, or received as a mentor."),
    Action("get_question", "read", "GET /v1/questions/{question_id}", "/questions/{question_id}", "Read one short question and its answer."),
    Action("answer_question", "outward", "POST /v1/questions/{question_id}/answer", "/questions/{question_id}", "Answer a short question, as the mentor it was sent to."),
    Action("decline_question", "outward", "POST /v1/questions/{question_id}/decline", "/questions/{question_id}", "Decline a short question with a reason, as its mentor. A paid question is refunded."),
    # group sessions
    Action("list_group_sessions", "read", "GET /v1/office-hours", "/office-hours", "Search public sessions by topic, description or mentor with q. Filter by free or paid price and available seats. Use skip to continue."),
    Action("get_group_session", "read", "GET /v1/office-hours/{office_hour_id}", GROUP, "Read one group session: topic, time, price and free seats."),
    Action("get_my_group_seat", "read", "GET /v1/office-hours/{office_hour_id}/seat", GROUP, "See the person's own seat in a group session, its meeting link and questions."),
    Action("join_group_session", "outward", "POST /v1/office-hours/{office_hour_id}/register", GROUP, "Take a seat in a group session. A paid one answers with a payment link that the person opens.", undo="leave_group_session"),
    Action("leave_group_session", "outward", "DELETE /v1/office-hours/{office_hour_id}/seat", GROUP, "Give back a seat in a group session.", undo="join_group_session"),
    Action("ask_group_question", "outward", "POST /v1/office-hours/{office_hour_id}/questions", GROUP, "Ask a question in a group session. Everybody in it can read it."),
    Action("create_group_session", "outward", "POST /v1/office-hours", GROUP, "Plan and publish a group session, as a mentor.", undo="cancel_group_session"),
    Action("cancel_group_session", "outward", "POST /v1/office-hours/{office_hour_id}/cancel", GROUP, "Cancel a group session, as its mentor. Everybody with a seat is told and refunded."),
    Action("mark_group_question_answered", "outward", "PATCH /v1/office-hours/{office_hour_id}/questions/{question_id}", GROUP, "Mark a question of a group session as answered or open again, as its mentor.", undo="mark_group_question_answered with the opposite value"),
    # working as a mentor
    Action("get_my_mentor_profile", "read", "GET /v1/mentors/me", "/mentor", "Read the person's own mentor profile and offerings."),
    Action("become_mentor", "outward", "POST /v1/mentors/me", "/mentor", "Become a mentor: create and publish a mentor profile. The bank account is added on the page.", undo="update_mentor_profile", without=BANK),
    Action("update_mentor_profile", "outward", "PUT /v1/mentors/me", "/mentor", "Edit the person's public mentor profile, skills, meeting link or vacation. Send only what changes.", undo="update_mentor_profile with the earlier values", without=BANK),
    Action("get_my_mentor_hours", "read", "GET /v1/mentors/me/availability", "/mentor/availability", "Read the mentor's own weekly hours and exceptions."),
    Action("set_mentor_hours", "outward", "PUT /v1/mentors/me/availability", "/mentor/availability", "Set the weekly hours people can book, and days off. It replaces all hours, so read get_my_mentor_hours first and send everything that should stay.", undo="set_mentor_hours with the earlier hours", whole=("rules", "exceptions")),
    Action("create_offering", "outward", "POST /v1/offerings", "/mentor/offerings", "Create an offering: a kind of session or short question with its length and price.", undo="archive_offering"),
    Action("update_offering", "outward", "PUT /v1/offerings/{offering_id}", "/mentor/offerings", "Edit an offering's title, text, length, price or questions, or switch it on or off. Send only what changes.", undo="update_offering with the earlier values"),
    Action("archive_offering", "outward", "DELETE /v1/offerings/{offering_id}", "/mentor/offerings", "Take an offering off the profile. Booked sessions stay.", undo="update_offering with is_active true"),
    Action("list_my_earnings", "read", "GET /v1/mentors/me/earnings", "/earnings", "List what the mentor earned and what was paid out."),
    # the account
    Action("get_my_account", "read", "GET /v1/me", "/account", "See the person's name here, their workspaces, and whether they are a mentor."),
    Action("export_my_data", "critical", "GET /v1/me/export", "/account", "Download everything Tajrobe knows about the person. The file is taken on the page."),
    Action("delete_my_data", "critical", "DELETE /v1/me", "/account", "Delete the person's Tajrobe data for good and cancel what is ahead. The person presses the button."),
    # Resana staff
    Action("list_staff_disputes", "read", "GET /v1/ops/disputes", "/console", "Staff: list complaints about sessions that wait for a decision."),
    Action("list_staff_reports", "read", "GET /v1/ops/reports", "/console", "Staff: list reports about people that wait for a decision."),
    Action("list_staff_payouts", "read", "GET /v1/ops/payouts", "/console", "Staff: list payments to mentors that were not sent yet. Bank accounts are shown on the page only."),
    Action("list_staff_refunds", "read", "GET /v1/ops/refunds", "/console", "Staff: list refunds that were not sent yet."),
    Action("decide_dispute", "critical", "POST /v1/ops/disputes/{id_}/decide", "/console", "Staff: decide a complaint and how much is refunded."),
    Action("decide_report", "critical", "POST /v1/ops/reports/{id_}/decide", "/console", "Staff: decide a report about a person, and whether the mentor is suspended."),
    Action("record_transfer", "critical", "POST /v1/ops/{kind}/{id_}/sent", "/console", "Staff: record a bank transfer that was already made."),
)  # fmt: skip

# routes behind the tools of server.py
COVERED = {
    "POST /v1/bookings/search": "search_records",
    "POST /v1/questions/search": "search_records",
    "GET /v1/mentors": "find_mentors",
    "GET /v1/mentors/{mentor_id}/availability": "get_mentor_slots",
    "GET /v1/bookings": "list_my_sessions",
    "POST /v1/holds": "book_session",
    "GET /v1/holds/{hold_id}": "book_session",
    "POST /v1/bookings": "book_session",
    "POST /v1/questions": "ask_question",
}
NO_TOOL = {
    "GET /v1/blocks/{mentor_id}": "only the signed-in person sees their own block status on the mentor's profile",
    "POST /v1/bookings/{booking_id}/receipt": "only the payer checks the private receipt on the session page",
    "PUT /v1/mentors/{mentor_id}/favourite": "a private list of the pages: the heart on a mentor's card",
    "DELETE /v1/mentors/{mentor_id}/favourite": "a private list of the pages: the heart on a mentor's card",
    "GET /v1/mentors/favourites": "a private list of the pages, on /mentors/favourites",
    "POST /v1/files": "raw file bytes: the person adds a file or recording on the page",
    "GET /v1/bookings/{booking_id}/files/{file_id}": "a signed file address: the file opens on the session's page",
    "GET /v1/questions/{question_id}/audio/{part}": "a signed file address: the recording plays on the question's page",
    "POST /v1/mentors/me/verify-email": "proof of a work address: the code goes to the person, who types it on /mentor",
    "POST /v1/mentors/me/confirm-email": "a one-time code: only the person types it, on /mentor",
    "GET /v1/me/calendar": "the private calendar address is a key: it is shown on /account only",
    "GET /v1/me/calendar.ics": "only the account holder can download the calendar",
    "GET /v1/calendar.ics": "read by calendar apps with the private address",
    "GET /v1/mentors/me/calendar.ics": "read by calendar apps with the private address",
    "GET /v1/mentors/{mentor_id}/calendar.ics": "read by calendar apps with the private address",
}


def _routes() -> dict[str, APIRoute]:
    found = {}
    for module in (
        me,
        mentor_dashboard,
        availability,
        mentors,
        bookings,
        questions,
        office_hours,
        trust,
    ):
        for route in module.router.routes:
            if isinstance(route, APIRoute):
                found.update({f"{method} {route.path}": route for method in route.methods or ()})
    return found


ROUTES = _routes()


@dataclass(frozen=True)
class Input:
    name: str  # what the tool calls it
    source: str  # what the route calls it
    place: Literal["path", "query", "body"]
    annotation: Any
    default: Any = inspect.Parameter.empty


def _bare(annotation: Any) -> tuple[Any, tuple[Any, ...]]:
    if typing.get_origin(annotation) is Annotated:
        first, *rest = typing.get_args(annotation)
        return first, tuple(rest)
    return annotation, ()


def _body(model: type[BaseModel], action: Action) -> Iterator[Input]:
    for name, field in model.model_fields.items():
        if name in action.without:
            continue
        marks = [
            *field.metadata,
            *([Field(description=field.description)] if field.description else []),
        ]
        annotation = Annotated[field.annotation, *marks] if marks else field.annotation
        if name.endswith("_toman"):
            annotation = Toman | None if type(None) in typing.get_args(field.annotation) else Toman
        if field.is_required() or name in action.whole:
            default = inspect.Parameter.empty
        else:
            default = field.get_default(call_default_factory=True)
        yield Input(NAMES.get(name, name), name, "body", annotation, default)


def inputs(action: Action) -> list[Input]:
    """The tool's arguments, read from the route itself: its path, its query and the fields of its body."""
    route = ROUTES[action.route]
    hints = typing.get_type_hints(route.endpoint, include_extras=True)
    found: list[Input] = []
    for name, parameter in inspect.signature(route.endpoint).parameters.items():
        if hints.get(name) is Response:
            continue  # FastAPI injects the outgoing response to set private headers.
        if action.name == "list_group_sessions" and name == "limit":
            continue
        if name == "offset":  # ``run`` reads all pages of a list and shows it by ``skip``
            continue
        annotation, marks = _bare(hints[name])
        if isinstance(parameter.default, DependsMarker) or any(
            isinstance(m, DependsMarker) for m in marks
        ):
            continue
        if f"{{{name}}}" in route.path:
            found.append(Input(NAMES.get(name, name), name, "path", annotation))
        elif inspect.isclass(annotation) and issubclass(annotation, BaseModel):
            found.extend(_body(annotation, action))
        else:
            default = parameter.default
            if isinstance(default, QueryMarker):
                default = default.get_default(call_default_factory=True)
                default = inspect.Parameter.empty if default is PydanticUndefined else default
            found.append(Input(NAMES.get(name, name), name, "query", annotation, default))
    return sorted(found, key=lambda one: one.default is not inspect.Parameter.empty)


def shown_of(total: int, skip: int, shown: int) -> dict[str, Any]:
    """What every list says about itself, so that nothing is left out in silence."""
    left = max(0, total - skip - shown)
    said: dict[str, Any] = {"total": total, "shown": f"{shown} of {total}"}
    return said | (
        {"more": f"{left} more: call again with skip={skip + shown}"} if left and shown else {}
    )


def _lists(action: Action) -> bool:
    return action.kind == "read" and typing.get_origin(ROUTES[action.route].response_model) is list


def scope_of(action: Action) -> str | None:
    """The scope the route itself asks for; none for what any signed-in person or visitor may see."""
    for dependency in ROUTES[action.route].dependant.dependencies:
        if scope := getattr(dependency.call, "scope", None):
            return str(scope)
    return None


def _shown(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _shown(item) for key, item in value.items() if key not in SECRET}
    if isinstance(value, list):
        return [_shown(item) for item in value]
    return value


def _address(action: Action, values: dict[str, Any], result: Any = None) -> str:
    known = {**values}
    if isinstance(result, dict) and "id" in result:
        known.setdefault("group_session_id", result["id"])
    path = re.sub(r"\{(\w+)\}", lambda m: str(known.get(m[1], "")), action.page)
    return f"{settings.public_url.rstrip('/')}{path.rstrip('/')}"


def _refusal(response: httpx.Response, link: str) -> ToolError:
    try:
        problem = response.json()
    except ValueError:
        problem = {}
    fallback = {
        401: "unauthenticated",
        403: "forbidden",
        404: "not_found",
        409: "conflict",
        422: "invalid",
        429: "too_many",
    }
    code = problem.get("code") or fallback.get(
        response.status_code, "unavailable" if response.status_code >= 500 else "refused"
    )
    wrong = "; ".join(
        f"{p.get('name') or p.get('loc')}: {p.get('reason') or p.get('msg')}"
        for p in problem.get("invalid_params") or []
    )
    why = problem.get("detail") or problem.get("title") or "Tajrobe did not answer"
    next_step = (
        "Try again in a moment"
        if response.status_code >= 500
        else "Correct it and try again, or do it on the page"
    )
    return ToolError(
        f"{code}: {why}{f' ({wrong})' if wrong else ''}. Nothing was changed. {next_step}: {link}"
    )


async def run(action: Action, ctx: Context, given: dict[str, Any]) -> dict[str, Any]:
    """One call of a tool: who asks, may they, does a person have to agree, then the page's own route."""
    from tajrobe_api.main import (
        app,  # main builds the MCP server, so it cannot be imported at the top
    )

    scope = scope_of(action)
    person = await (caller(ctx, scope) if scope else person_calling(ctx))
    fields = inputs(action)
    lists = _lists(action)
    skip = max(0, given.pop("skip", 0)) if lists else 0
    known = {f.name for f in fields} | ({"skip"} if lists else set())
    if action.kind == "read":
        known.add("limit")  # a list has a fixed length and says when there is more
    if unknown := set(sent(ctx)) - known:
        raise ToolError(
            f"unknown_input: {', '.join(sorted(unknown))}. Nothing was done; the inputs are {sorted(f.name for f in fields)}"
        )
    # an empty value means "not said"; the routes keep what is not sent
    values = {f.name: v for f in fields if (v := to_jsonable_python(given.get(f.name))) is not None}
    method, path = action.route.split(" ", 1)
    target = address(re.sub(r"\w+(?=\})", lambda m: NAMES.get(m[0], m[0]), path), values)
    link = _address(action, values)
    money = entered(values)
    tool = f"tajrobe.{action.name}"
    if action.kind == "critical":
        return {
            "status": "needs_person",
            "message": "Nothing was done. Give the person this link; they press the button there.",
            "link": link,
            "to_fill_in": values,
            **money,
        }
    if action.kind != "read":
        said = ", ".join(
            f"{key}: {in_words(value) if key.endswith('_toman') else value}"
            for key, value in values.items()
        )
        first = action.text.split(". ")[0].rstrip(".")
        pending = await outward_gate(
            person, tool=tool, summary=f"{first} ({said})"[:500], arguments=sent(ctx)
        )
        if pending:
            return {
                **pending,
                **money,
                "message": "Nothing was done yet: the person must agree in Resana first.",
                "link": link,
            }
    parts: dict[str, dict[str, Any]] = {"path": {}, "query": {}, "body": {}}
    for field in fields:
        if field.name in values:
            parts[field.place][field.source] = values[field.name]
    request = ctx.request_context.request
    headers = {"Authorization": f"Bearer {person.token}"}
    for name in ("x-resana-org", "accept-language"):
        if request is not None and (value := request.headers.get(name)):
            headers[name] = value
    body = parts["body"] if any(f.place == "body" for f in fields) else None
    with passed_the_gate(person):
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app, raise_app_exceptions=False),
            base_url="http://tajrobe",
            timeout=90,
        ) as http:

            async def ask(**page: int) -> Any:
                response = await http.request(
                    method,
                    target,
                    params=parts["query"] | page,
                    json=body,
                    headers=headers,
                )
                if response.status_code >= 400:
                    raise _refusal(response, link)
                if action.name == "list_group_sessions":
                    return response.json(), int(response.headers["X-Total-Count"])
                return response.json() if response.content else None

            if action.name == "list_group_sessions":
                rows, total = await ask(offset=skip, limit=ROWS)
                return {
                    **shown_of(total, skip, len(rows)),
                    "status": "ok",
                    "link": link,
                    "result": _shown(rows),
                }
            result = await ask()
            if lists and "offset" in inspect.signature(ROUTES[action.route].endpoint).parameters:
                while page := await ask(offset=len(result)):
                    result += page
    result = _shown(result)
    answer: dict[str, Any] = {**money, "status": "ok", "link": _address(action, values, result)}
    if action.kind != "read":
        answer["changed"] = action.text.split(". ")[0].rstrip(".")
        answer["undo"] = action.undo or "This cannot be undone here."
    if isinstance(result, list):
        rows = result[skip : skip + ROWS]
        answer |= shown_of(len(result), skip, len(rows))
        result = rows
    answer["result"] = result
    return answer


def _tool(action: Action) -> Callable[..., Awaitable[dict[str, Any]]]:
    async def call(ctx: Context, **given: Any) -> dict[str, Any]:
        try:
            return await run(action, ctx, given)
        except HTTPException as exc:
            raise ToolError(f"refused: {exc.detail}") from exc

    fields = inputs(action)
    keyword = inspect.Parameter.KEYWORD_ONLY
    call.__name__ = action.name
    call.__annotations__ = {
        "ctx": Context,
        **{f.name: f.annotation for f in fields},
        **({"skip": int} if _lists(action) else {}),
        "return": dict[str, Any],
    }
    call.__signature__ = inspect.Signature(  # type: ignore[attr-defined]
        [
            inspect.Parameter("ctx", inspect.Parameter.POSITIONAL_OR_KEYWORD, annotation=Context),
            *(
                inspect.Parameter(f.name, keyword, annotation=f.annotation, default=f.default)
                for f in fields
            ),
            *(
                [inspect.Parameter("skip", keyword, annotation=int, default=0)]
                if _lists(action)
                else []
            ),
        ],
        return_annotation=dict[str, Any],
    )
    return call


def add_actions(server: MCPServer[Any]) -> None:
    for action in ACTIONS:
        server.add_tool(_tool(action), name=action.name, description=action.text)


FIVE: dict[str, Kind] = {
    "find_mentors": "read",
    "get_mentor_slots": "read",
    "list_my_sessions": "read",
    "search_records": "read",
    "book_session": "outward",
    "ask_question": "outward",
}


def tools() -> dict[str, Kind]:
    """Every tool with its class, as deploy/resana/product.yaml must list them."""
    return {**FIVE, **{action.name: action.kind for action in ACTIONS}}


def table() -> str:
    """docs/agent-actions.md."""
    lines = [
        "# What the assistant can do in Tajrobe",
        "",
        "Printed by `python -m tajrobe_api.mcp.actions` from `apps/api/src/tajrobe_api/mcp/actions.py`; do not edit it here.",
        "",
        "- `read` looks, `write` changes only the person's own list and can be undone. Core's policy can stop both kinds of change.",
        "- `outward`: another person sees it, or it may cost money. An agent gets `pending_approval` until the person agrees in Resana.",
        "- `critical`: the tool does nothing. It answers with the page and what to fill in there, and the person presses the button.",
        "",
        "| Action of the API | Tool | Class | Page |",
        "|---|---|---|---|",
    ]
    by_route = {action.route: action for action in ACTIONS}
    for route in ROUTES:
        if action := by_route.get(route):
            lines.append(f"| `{route}` | `{action.name}` | {action.kind} | `{action.page}` |")
        elif tool := COVERED.get(route):
            lines.append(f"| `{route}` | `{tool}` | {FIVE[tool]} | |")
        else:
            lines.append(f"| `{route}` | none: {NO_TOOL.get(route, 'MISSING')} | | |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import sys

    sys.stdout.write(json.dumps(tools(), indent=2) if "--tools" in sys.argv else table())
