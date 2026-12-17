"""Disputes, reports, a person's own data, and the staff desk."""

import uuid
from datetime import datetime
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.database import get_db
from tajrobe_api.models import DisputeRecord
from tajrobe_api.routers.paging import Offset
from tajrobe_api.security.auth import OpsRead, OpsWrite, SafetyWrite, SessionsRead, booking_for
from tajrobe_api.services.dsr_service import DSRService
from tajrobe_api.services.safety_service import SafetyService

router = APIRouter(tags=["Trust and safety"])
Db = Annotated[AsyncSession, Depends(get_db)]


class OpenDisputeRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=100)
    details: str = Field(min_length=10, max_length=4000)


class DisputeResponse(BaseModel):
    id: uuid.UUID
    booking_id: uuid.UUID
    reason: str
    status: str
    created_at: datetime
    resolved_at: datetime | None = None

    model_config = {"from_attributes": True}


class DisputeForStaff(DisputeResponse):
    initiator_id: str
    details: str
    resolution_notes: str | None = None


class ReportRequest(BaseModel):
    booking_id: uuid.UUID | None = None
    mentor_id: uuid.UUID | None = None
    reason: str = Field(min_length=3, max_length=100)
    details: str = Field(min_length=5, max_length=4000)
    block_user: bool = True


class ReportResponse(BaseModel):
    id: uuid.UUID
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ReportForStaff(ReportResponse):
    reporter_id: str
    reported_user_id: str
    booking_id: uuid.UUID | None = None
    reason: str
    details: str
    resolution_notes: str | None = None


class PayoutForStaff(BaseModel):
    id: uuid.UUID
    mentor_id: uuid.UUID
    ref_type: str
    ref_id: uuid.UUID
    gross_amount_toman: int
    commission_amount_toman: int
    net_amount_toman: int
    sheba_number: str | None = None
    status: str
    transfer_ref: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class RefundForStaff(BaseModel):
    id: uuid.UUID
    ref_type: str
    ref_id: uuid.UUID
    user_id: str
    org_id: str | None = None
    payment_id: str
    amount_toman: int
    goodwill_toman: int
    status: str
    transfer_ref: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class DecideDisputeRequest(BaseModel):
    refund_percent: int = Field(ge=0, le=100)
    notes: str = Field(min_length=5, max_length=2000)


class DecideReportRequest(BaseModel):
    notes: str = Field(min_length=5, max_length=2000)
    suspend_mentor: bool = False


class TransferRequest(BaseModel):
    transfer_ref: str = Field(min_length=4, max_length=100)


@router.post("/v1/bookings/{booking_id}/dispute", status_code=status.HTTP_201_CREATED)
async def open_dispute(
    user: SafetyWrite, booking_id: uuid.UUID, body: OpenDisputeRequest, db: Db
) -> DisputeResponse:
    """Stops the settlement of a finished session until staff decide."""
    booking, _ = await booking_for(db, booking_id, user)
    record = await SafetyService(db).dispute(booking, user.user_id, body.reason, body.details)
    return DisputeResponse.model_validate(record)


@router.get("/v1/bookings/{booking_id}/disputes")
async def list_disputes(user: SessionsRead, booking_id: uuid.UUID, db: Db) -> list[DisputeResponse]:
    await booking_for(db, booking_id, user)
    rows = await db.scalars(
        select(DisputeRecord)
        .where(DisputeRecord.booking_id == booking_id)
        .order_by(DisputeRecord.created_at.desc())
    )
    return [DisputeResponse.model_validate(d) for d in rows.all()]


@router.post("/v1/reports", status_code=status.HTTP_201_CREATED)
async def report_person(user: SafetyWrite, body: ReportRequest, db: Db) -> ReportResponse:
    """Report the other person in a session, or a mentor, and stop them reaching you."""
    booking = None
    if body.booking_id:
        booking, _ = await booking_for(db, body.booking_id, user)
    record = await SafetyService(db).report(
        user.user_id,
        booking=booking,
        mentor_id=body.mentor_id,
        reason=body.reason,
        details=body.details,
        block=body.block_user,
    )
    return ReportResponse.model_validate(record)


class MentorBlock(BaseModel):
    blocked_by_me: bool


@router.get("/v1/blocks/{mentor_id}")
async def my_block(
    user: SafetyWrite, mentor_id: uuid.UUID, response: Response, db: Db
) -> MentorBlock:
    """Check whether you blocked this mentor. Never reveals the mentor's block list."""
    response.headers["Cache-Control"] = "private, no-store"
    return MentorBlock(blocked_by_me=await SafetyService(db).blocked_by_me(user.user_id, mentor_id))


@router.delete("/v1/blocks/{mentor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def unblock(user: SafetyWrite, mentor_id: uuid.UUID, db: Db) -> None:
    await SafetyService(db).unblock(user.user_id, mentor_id)


@router.get("/v1/me/export")
async def export_my_data(user: SafetyWrite, db: Db) -> dict[str, Any]:
    return await DSRService(db).export_user_data(user.user_id)


@router.delete("/v1/me")
async def delete_my_data(user: SafetyWrite, db: Db) -> dict[str, Any]:
    """Cancels what is ahead, then erases; money still owed is settled first."""
    result = await DSRService(db).request_deletion(user.user_id)
    await db.commit()
    return result


@router.get("/v1/ops/disputes")
async def ops_disputes(
    user: OpsRead, db: Db, done: bool = False, offset: Offset = 0
) -> list[DisputeForStaff]:
    rows = await SafetyService(db).queue("disputes", done, offset)
    return [DisputeForStaff.model_validate(r) for r in rows]


@router.post("/v1/ops/disputes/{id_}/decide")
async def decide_dispute(
    user: OpsWrite, id_: uuid.UUID, body: DecideDisputeRequest, db: Db
) -> DisputeForStaff:
    record = await SafetyService(db).decide_dispute(
        id_, user.user_id, body.refund_percent, body.notes
    )
    return DisputeForStaff.model_validate(record)


@router.get("/v1/ops/reports")
async def ops_reports(
    user: OpsRead, db: Db, done: bool = False, offset: Offset = 0
) -> list[ReportForStaff]:
    rows = await SafetyService(db).queue("reports", done, offset)
    return [ReportForStaff.model_validate(r) for r in rows]


@router.post("/v1/ops/reports/{id_}/decide")
async def decide_report(
    user: OpsWrite, id_: uuid.UUID, body: DecideReportRequest, db: Db
) -> ReportForStaff:
    record = await SafetyService(db).decide_report(
        id_, user.user_id, body.notes, body.suspend_mentor
    )
    return ReportForStaff.model_validate(record)


@router.get("/v1/ops/payouts")
async def ops_payouts(
    user: OpsRead, db: Db, done: bool = False, offset: Offset = 0
) -> list[PayoutForStaff]:
    rows = await SafetyService(db).queue("payouts", done, offset)
    return [PayoutForStaff.model_validate(r) for r in rows]


@router.get("/v1/ops/refunds")
async def ops_refunds(
    user: OpsRead, db: Db, done: bool = False, offset: Offset = 0
) -> list[RefundForStaff]:
    rows = await SafetyService(db).queue("refunds", done, offset)
    return [RefundForStaff.model_validate(r) for r in rows]


@router.post("/v1/ops/{kind}/{id_}/sent")
async def record_transfer(
    user: OpsWrite,
    kind: Literal["payouts", "refunds"],
    id_: uuid.UUID,
    body: TransferRequest,
    db: Db,
) -> dict[str, str]:
    """Record a bank transfer staff already made. Tajrobe moves no money itself."""
    record = await SafetyService(db).record_transfer(kind, id_, body.transfer_ref)
    return {"id": str(record.id), "status": record.status}
