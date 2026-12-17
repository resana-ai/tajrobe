"""Send committed outbox rows: events to Kafka, notices to Core (``python -m tajrobe_api.events.relay``)."""

import json
import logging
import signal
from datetime import UTC, datetime, timedelta
from typing import Protocol

import anyio
from aiokafka.errors import (
    KafkaConnectionError,
    MessageSizeTooLargeError,
    RecordListTooLargeError,
    RecordTooLargeError,
)
from sqlalchemy import ColumnElement, Select, and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import aliased
from tajrobe_api.config import settings
from tajrobe_api.database import async_session_factory, engine
from tajrobe_api.events.envelope import topic_of
from tajrobe_api.events.open_work import reason, refused
from tajrobe_api.events.outbox import NOTICE, OutboxEvent
from tajrobe_api.services.core_client import CoreClient, CoreError, get_core_client

log = logging.getLogger("tajrobe.relay")


class Producer(Protocol):
    async def send_and_wait(
        self, topic: str, value: bytes, key: bytes, headers: list[tuple[str, bytes]]
    ) -> object: ...


# this event will never fit, however often it is sent
TOO_LARGE = (MessageSizeTooLargeError, RecordListTooLargeError, RecordTooLargeError)


def due(*which: ColumnElement[bool]) -> Select[OutboxEvent]:
    """Oldest first. While an event waits for its next try, the later ones of the same record wait behind it."""
    before = aliased(OutboxEvent)
    behind = (
        select(before.id)
        .where(
            before.aggregate_id == OutboxEvent.aggregate_id,
            before.published_at.is_(None),
            before.refused_at.is_(None),
        )
        .where(
            before.retry_at > func.now(),
            or_(
                before.created_at < OutboxEvent.created_at,
                and_(before.created_at == OutboxEvent.created_at, before.id < OutboxEvent.id),
            ),
        )
        .exists()
    )
    return (
        select(OutboxEvent)
        .where(OutboxEvent.published_at.is_(None), OutboxEvent.refused_at.is_(None), *which)
        .where(or_(OutboxEvent.retry_at.is_(None), OutboxEvent.retry_at <= func.now()), ~behind)
        .order_by(OutboxEvent.created_at, OutboxEvent.id)
    )


def set_aside(row: OutboxEvent, exc: Exception) -> None:
    """Refused for good. The row stays, with the reason, and the rest goes on."""
    row.refused_at, row.error = datetime.now(UTC), reason(exc)
    log.error("refused for good: id=%s type=%s %s", row.id, row.event_type, row.error)


def hold(row: OutboxEvent, exc: Exception) -> None:
    """Tried again later, for as long as it takes."""
    row.retry_count = (row.retry_count or 0) + 1
    row.retry_at = datetime.now(UTC) + timedelta(seconds=min(2 ** min(row.retry_count, 9), 300))
    row.error = reason(exc)
    log.error("held: id=%s type=%s tries=%s %s", row.id, row.event_type, row.retry_count, row.error)


async def _one_relay(session: AsyncSession, name: str) -> None:
    """One at a time, to the end of the transaction, so that events of one record cannot overtake each other."""
    await session.execute(select(func.pg_advisory_xact_lock(func.hashtextextended(name, 0))))


async def _events(session: AsyncSession, producer: Producer, batch: int) -> int:
    """Kafka away: it raises and nothing is marked. One event that fails lets the others go on."""
    done = 0
    for row in (await session.scalars(due(OutboxEvent.event_type != NOTICE).limit(batch))).all():
        done += 1
        try:
            await producer.send_and_wait(
                topic_of(row.event_type),
                value=json.dumps(row.payload, ensure_ascii=False).encode(),
                key=row.aggregate_id.encode(),
                headers=[("content-type", b"application/cloudevents+json")],
            )
        except OSError, KafkaConnectionError:
            raise
        except TOO_LARGE as exc:
            set_aside(row, exc)
        except Exception as exc:
            hold(row, exc)
            break  # the next round leaves this one out
        else:
            await session.delete(row)  # delivered; keeping it would keep who it was about
    return done


async def _notices(session: AsyncSession, core: CoreClient, batch: int) -> int:
    done = 0
    for row in (await session.scalars(due(OutboxEvent.event_type == NOTICE).limit(batch))).all():
        done += 1
        try:
            await core.notify(user_id=row.aggregate_id, key=f"notice:{row.id}", **row.payload)
        except CoreError as exc:
            if refused(exc):
                set_aside(row, exc)
                continue
            hold(row, exc)  # Core is away or busy: that says nothing about the notice
            break
        await session.delete(row)
    return done


async def relay_once(
    factory: async_sessionmaker[AsyncSession],
    producer: Producer | None,
    core: CoreClient,
    batch: int = 100,
) -> int:
    """How many rows were dealt with. Events and notices do not wait for each other. Without a producer, events stay
    queued and only notices go out."""
    async with factory() as session, session.begin():
        await _one_relay(session, "tajrobe-notices")
        done = await _notices(session, core, batch)
    if producer is not None:
        async with factory() as session, session.begin():
            await _one_relay(session, "tajrobe-events")
            done += await _events(session, producer, batch)
    return done


async def main() -> None:  # pragma: no cover - a loop around relay_once
    logging.basicConfig(level=logging.INFO)
    producer = None
    if settings.kafka_bootstrap:
        from aiokafka import AIOKafkaProducer

        producer = AIOKafkaProducer(
            bootstrap_servers=settings.kafka_bootstrap, enable_idempotence=True, acks="all"
        )
        await producer.start()
    else:
        log.warning("KAFKA_BOOTSTRAP is not set: events stay queued, notices are still sent")
    stop = anyio.Event()
    try:
        async with anyio.create_task_group() as tg:

            async def watch() -> None:
                with anyio.open_signal_receiver(signal.SIGTERM, signal.SIGINT) as signals:
                    async for _ in signals:
                        stop.set()
                        return

            tg.start_soon(watch)
            while not stop.is_set():
                try:
                    done = await relay_once(async_session_factory, producer, get_core_client())
                except OSError, KafkaConnectionError:
                    log.exception("Kafka or the database is away, trying again")
                    done = 0
                if done == 0:
                    with anyio.move_on_after(1):
                        await stop.wait()
            tg.cancel_scope.cancel()
    finally:
        if producer is not None:
            await producer.stop()
        await engine.dispose()


if __name__ == "__main__":
    anyio.run(main)
