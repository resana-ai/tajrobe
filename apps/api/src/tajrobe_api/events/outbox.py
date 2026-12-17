"""What this transaction wants to tell the outside world: Kafka events and Core inbox notices.

Both are rows written with the change itself and sent later by ``tajrobe_api.events.relay``.
"""

import datetime
import uuid
from typing import Any

from sqlalchemy import JSON, DateTime, Integer, String, Uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column
from tajrobe_api.config import settings
from tajrobe_api.database import Base
from tajrobe_api.events.envelope import make_event

NOTICE = "notice"


def _now() -> datetime.datetime:
    return datetime.datetime.now(datetime.UTC)


class OutboxEvent(Base):
    __tablename__ = "outbox_events"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    event_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    aggregate_type: Mapped[str] = mapped_column(String(50), nullable=False)
    aggregate_id: Mapped[str] = mapped_column(String(64), nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now, index=True
    )
    published_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    retry_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    # it will never be taken; ``error`` says why
    refused_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    error: Mapped[str | None] = mapped_column(String(200))


class OpenWork(Base):
    """Something owed that could not be done yet. See ``open_work``."""

    __tablename__ = "open_work"

    id: Mapped[str] = mapped_column(String(200), primary_key=True)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)  # event | result | notice | usage
    body: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, default=0, server_default="0", nullable=False)
    next_try_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now, index=True
    )
    refused_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    error: Mapped[str | None] = mapped_column(String(200))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )


class ProcessedEvent(Base):
    __tablename__ = "processed_events"

    id: Mapped[str] = mapped_column(String(120), primary_key=True)
    processed_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )


def emit(
    session: AsyncSession,
    type_: str,
    *,
    aggregate: str,
    id_: uuid.UUID,
    data: dict[str, Any],
    org_id: str | None = None,
) -> None:
    """Queue ``tajrobe.<noun>.<verb>``. ``data`` holds ids, times and statuses, never personal data."""
    event = make_event(
        type_, subject=f"{aggregate}/{id_}", data=data, source=settings.public_url, org_id=org_id
    )
    session.add(
        OutboxEvent(
            event_type=type_, aggregate_type=aggregate, aggregate_id=str(id_), payload=event
        )
    )


def notify(
    session: AsyncSession,
    user_id: str,
    kind: str,
    *,
    title: tuple[str, str],
    body: tuple[str, str],
    path: str,
) -> None:
    """Queue a notice for Core's inbox. ``title`` and ``body`` are (Persian, English)."""
    session.add(
        OutboxEvent(
            event_type=NOTICE,
            aggregate_type="user",
            aggregate_id=user_id,
            payload={
                "kind": f"tajrobe.{kind}",
                "title": {"fa": title[0], "en": title[1]},
                "body": {"fa": body[0], "en": body[1]},
                "link": f"{settings.public_url.rstrip('/')}{path}",
            },
        )
    )
