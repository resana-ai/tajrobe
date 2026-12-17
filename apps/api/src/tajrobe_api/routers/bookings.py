"""One-to-one sessions: hold a time, book it, and everything until it is settled."""

import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.database import get_db
from tajrobe_api.errors import not_found
from tajrobe_api.routers.paging import Offset
from tajrobe_api.schemas.booking import (
    AcceptTimeRequest,
    AttendanceRecordResponse,
    BookingDetailResponse,
    BookingResponse,
    CancelRequest,
    ConnectionProblemRequest,
    CreateBookingRequest,
    CreateHoldRequest,
    HeldTime,
    JoinResponse,
    MeetingLinkRequest,
    Preparation,
    PreparationDraft,
    ProposeTimesRequest,
    SlotHoldResponse,
)
from tajrobe_api.schemas.completion import (
    CreateReviewRequest,
    CreateSessionNoteRequest,
    DraftNotesRequest,
    DraftNotesResponse,
    ReviewResponse,
    SessionNoteResponse,
    UpdateActionItemRequest,
)
from tajrobe_api.security.auth import (
    BookingsRead,
    BookingsWrite,
    ReviewsWrite,
    SessionsRead,
    SessionsWrite,
    booking_for,
)
from tajrobe_api.services import files
from tajrobe_api.services.booking_service import BookingService
from tajrobe_api.services.history_search import HistoryPage, HistorySearch, history
from tajrobe_api.services.hold_service import HoldService
from tajrobe_api.services.session_service import SessionService

router = APIRouter(tags=["Sessions"])
Db = Annotated[AsyncSession, Depends(get_db)]
P = "/v1/bookings/{booking_id}"


@router.post("/v1/holds", status_code=status.HTTP_201_CREATED)
async def create_slot_hold(
    user: BookingsWrite, body: CreateHoldRequest, db: Db
) -> SlotHoldResponse:
    """Keep an open time for ten minutes."""
    return await HoldService(db).create_hold(body, mentee_id=user.user_id)


@router.get("/v1/holds/{hold_id}")
async def get_held_time(user: BookingsRead, hold_id: uuid.UUID, db: Db) -> HeldTime:
    return await HoldService(db).read(hold_id, user.user_id)


@router.post("/v1/bookings", status_code=status.HTTP_201_CREATED)
async def create_booking(
    user: BookingsWrite, body: CreateBookingRequest, db: Db
) -> BookingResponse:
    """Book a held time. A paid one answers with Core's payment page and waits for it."""
    return await BookingService(db).create_booking(
        body, user.user_id, user.org_id, user.display_name
    )


@router.get("/v1/bookings")
async def list_bookings(
    user: BookingsRead,
    db: Db,
    role: Literal["mentee", "mentor"] = "mentee",
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Offset = 0,
) -> list[BookingDetailResponse]:
    return await BookingService(db).list_for(user.user_id, role, limit, offset)


@router.post("/v1/bookings/search")
async def search_my_bookings(user: BookingsRead, db: Db, body: HistorySearch) -> HistoryPage:
    """Search all my bookings by topic, contact or booking code, then return a page."""
    return await history(db, user.user_id, body, "bookings")


@router.get(P)
async def get_booking_detail(
    user: BookingsRead, booking_id: uuid.UUID, db: Db
) -> BookingDetailResponse:
    booking, role = await booking_for(db, booking_id, user)
    return await BookingService(db).detail(booking, role)


@router.post(P + "/receipt")
async def reconcile_receipt(
    user: BookingsWrite, booking_id: uuid.UUID, db: Db
) -> BookingDetailResponse:
    """Check the original checkout with Core after an interrupted payment. No new charge."""
    from tajrobe_api.services.payments import reconcile_booking

    booking, role = await booking_for(db, booking_id, user, "mentee")
    await reconcile_booking(db, booking, user.user_id)
    return await BookingService(db).detail(booking, role)


@router.get(P + "/files/{file_id}")
async def open_attached_file(
    user: SessionsRead, booking_id: uuid.UUID, file_id: str, db: Db
) -> dict[str, str]:
    """A short-lived link to a file the mentee attached."""
    booking, _ = await booking_for(db, booking_id, user)
    if not any(f["file_id"] == file_id for f in booking.pre_session_files or []):
        raise not_found("File")
    return {"url": await files.link(file_id)}


@router.post(P + "/cancel")
async def cancel_booking(
    user: BookingsWrite, booking_id: uuid.UUID, body: CancelRequest, db: Db
) -> BookingDetailResponse:
    _, role = await booking_for(db, booking_id, user)
    booking = await SessionService(db).cancel(booking_id, role, body.reason)
    return await BookingService(db).detail(booking, role)


@router.post(P + "/propose-reschedule")
async def propose_times(
    user: BookingsWrite, booking_id: uuid.UUID, body: ProposeTimesRequest, db: Db
) -> BookingDetailResponse:
    """The mentor suggests up to three other open times."""
    await booking_for(db, booking_id, user, "mentor")
    booking = await SessionService(db).propose_times(booking_id, body.start_times_utc)
    return await BookingService(db).detail(booking, "mentor")


@router.post(P + "/accept-reschedule")
async def accept_time(
    user: BookingsWrite, booking_id: uuid.UUID, body: AcceptTimeRequest, db: Db
) -> BookingDetailResponse:
    await booking_for(db, booking_id, user, "mentee")
    booking = await SessionService(db).accept_time(booking_id, body.selected_slot_index)
    return await BookingService(db).detail(booking, "mentee")


@router.post(P + "/decline-reschedule")
async def decline_times(
    user: BookingsWrite, booking_id: uuid.UUID, body: CancelRequest, db: Db
) -> BookingDetailResponse:
    """None of the suggested times work: the session is cancelled and owed back in full."""
    await booking_for(db, booking_id, user, "mentee")
    booking = await SessionService(db).cancel(booking_id, "reschedule_declined", body.reason)
    return await BookingService(db).detail(booking, "mentee")


@router.post(P + "/connection-problem")
async def connection_problem(
    user: BookingsWrite, booking_id: uuid.UUID, body: ConnectionProblemRequest, db: Db
) -> BookingDetailResponse:
    """The call failed: move it once, for free, to another open time."""
    _, role = await booking_for(db, booking_id, user)
    booking = await SessionService(db).connection_problem(
        booking_id, user.user_id, body.new_start_utc
    )
    return await BookingService(db).detail(booking, role)


@router.put(P + "/preparation")
async def prepare_session(
    user: BookingsWrite, booking_id: uuid.UUID, body: Preparation, db: Db
) -> BookingDetailResponse:
    """What the mentee wants the mentor to read first. Both sides see it."""
    await booking_for(db, booking_id, user, "mentee")
    booking = await SessionService(db).prepare(booking_id, body.situation, body.questions)
    return await BookingService(db).detail(booking, "mentee")


@router.post(P + "/preparation/draft")
async def draft_preparation(user: BookingsWrite, booking_id: uuid.UUID, db: Db) -> PreparationDraft:
    """Questions suggested by AI from the goal of the session. Nothing is saved."""
    booking, _ = await booking_for(db, booking_id, user, "mentee")
    return PreparationDraft(questions=await SessionService(db).draft_questions(booking))


@router.put(P + "/meeting-link")
async def set_meeting_link(
    user: SessionsWrite, booking_id: uuid.UUID, body: MeetingLinkRequest, db: Db
) -> BookingDetailResponse:
    await booking_for(db, booking_id, user, "mentor")
    booking = await SessionService(db).set_meeting_link(booking_id, body.meeting_url)
    return await BookingService(db).detail(booking, "mentor")


@router.post(P + "/join")
async def join_session(user: SessionsWrite, booking_id: uuid.UUID, db: Db) -> JoinResponse:
    _, role = await booking_for(db, booking_id, user)
    return JoinResponse(meeting_url=await SessionService(db).join(booking_id, user.user_id, role))


@router.get(P + "/attendance")
async def get_attendance(
    user: SessionsRead, booking_id: uuid.UUID, db: Db
) -> list[AttendanceRecordResponse]:
    await booking_for(db, booking_id, user)
    rows = await SessionService(db).attendance(booking_id)
    return [AttendanceRecordResponse.model_validate(r) for r in rows]


@router.post(P + "/no-show")
async def report_no_show(
    user: SessionsWrite, booking_id: uuid.UUID, db: Db
) -> BookingDetailResponse:
    _, role = await booking_for(db, booking_id, user)
    booking = await SessionService(db).report_no_show(booking_id, role)
    return await BookingService(db).detail(booking, role)


@router.post(P + "/complete")
async def complete_session(
    user: SessionsWrite, booking_id: uuid.UUID, db: Db
) -> BookingDetailResponse:
    _, role = await booking_for(db, booking_id, user)
    booking = await SessionService(db).complete(booking_id)
    return await BookingService(db).detail(booking, role)


@router.get(P + "/notes")
async def get_session_notes(
    user: SessionsRead, booking_id: uuid.UUID, db: Db
) -> SessionNoteResponse:
    await booking_for(db, booking_id, user)
    note = await SessionService(db).notes(booking_id)
    if note is None:
        raise not_found("Notes")
    return SessionNoteResponse.model_validate(note)


@router.post(P + "/notes")
async def save_session_notes(
    user: SessionsWrite, booking_id: uuid.UUID, body: CreateSessionNoteRequest, db: Db
) -> SessionNoteResponse:
    booking, _ = await booking_for(db, booking_id, user, "mentor")
    note = await SessionService(db).save_notes(
        booking, body.mentor_notes, [i.model_dump() for i in body.action_items]
    )
    return SessionNoteResponse.model_validate(note)


@router.post(P + "/notes/draft")
async def draft_session_notes(
    user: SessionsWrite, booking_id: uuid.UUID, body: DraftNotesRequest, db: Db
) -> DraftNotesResponse:
    """Tidy the mentor's rough notes with AI. Nothing is saved."""
    await booking_for(db, booking_id, user, "mentor")
    return await SessionService(db).draft_notes(body.raw_notes)


@router.patch(P + "/notes/action-items")
async def tick_action_item(
    user: SessionsWrite, booking_id: uuid.UUID, body: UpdateActionItemRequest, db: Db
) -> SessionNoteResponse:
    await booking_for(db, booking_id, user, "mentee")
    note = await SessionService(db).tick(booking_id, body.item_id, body.completed)
    return SessionNoteResponse.model_validate(note)


@router.get(P + "/review")
async def get_review(user: SessionsRead, booking_id: uuid.UUID, db: Db) -> ReviewResponse:
    await booking_for(db, booking_id, user)
    review = await SessionService(db).review_of(booking_id)
    if review is None:
        raise not_found("Review")
    return ReviewResponse.model_validate(review)


@router.post(P + "/review", status_code=status.HTTP_201_CREATED)
async def create_review(
    user: ReviewsWrite, booking_id: uuid.UUID, body: CreateReviewRequest, db: Db
) -> ReviewResponse:
    booking, _ = await booking_for(db, booking_id, user, "mentee")
    review = await SessionService(db).review(booking, body.rating, body.review_text)
    return ReviewResponse.model_validate(review)
