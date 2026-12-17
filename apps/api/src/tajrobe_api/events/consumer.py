"""Core's events, each applied once (``python -m tajrobe_api.events.consumer``)."""

import logging
import signal
from typing import Any

import anyio
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from tajrobe_api.config import settings
from tajrobe_api.database import async_session_factory, engine
from tajrobe_api.events.envelope import loads, topic_of
from tajrobe_api.events.open_work import receive
from tajrobe_api.events.outbox import ProcessedEvent
from tajrobe_api.services.core_client import privacy_user_id
from tajrobe_api.services.dsr_service import DSRService
from tajrobe_api.services.payments import invoice_paid

log = logging.getLogger("tajrobe.consumer")
GROUP = "tajrobe-api"


async def _dsr(session: AsyncSession, data: dict[str, Any]) -> None:
    await DSRService(session).handle_request(data)


async def _user_deleted(session: AsyncSession, data: dict[str, Any]) -> None:
    user_id = privacy_user_id(data["user_id"])
    await DSRService(session).request_deletion(user_id)


HANDLERS = {
    "core.invoice.paid": invoice_paid,
    "core.dsr.requested": _dsr,
    "core.user.deleted": _user_deleted,
}


async def handle(factory: async_sessionmaker[AsyncSession], raw: bytes) -> bool:
    """False for a duplicate or an event Tajrobe does not use. The effect and its id commit together."""
    event = loads(raw)
    handler = HANDLERS.get(event["type"])
    if handler is None:
        return False
    data = event.get("data")
    async with factory() as session, session.begin():
        fresh = await session.scalar(
            insert(ProcessedEvent)
            .values(id=event["id"])
            .on_conflict_do_nothing()
            .returning(ProcessedEvent.id)
        )
        if fresh is None:
            return False
        await handler(session, data if isinstance(data, dict) else {})
    log.info("event applied: type=%s id=%s", event["type"], event["id"])
    return True


async def main() -> None:  # pragma: no cover - a loop around handle
    logging.basicConfig(level=logging.INFO)
    if not settings.kafka_bootstrap:
        raise SystemExit("KAFKA_BOOTSTRAP is required: payments and data requests arrive as events")
    from aiokafka import AIOKafkaConsumer

    consumer = AIOKafkaConsumer(
        *{topic_of(t) for t in HANDLERS},
        bootstrap_servers=settings.kafka_bootstrap,
        group_id=GROUP,
        enable_auto_commit=False,
        auto_offset_reset="earliest",
    )
    await consumer.start()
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
                batch = await consumer.getmany(timeout_ms=500, max_records=100)
                for records in batch.values():
                    for record in records:
                        await receive(async_session_factory, handle, record.value)
                if batch:
                    await consumer.commit()
            tg.cancel_scope.cancel()
    finally:
        await consumer.stop()
        await engine.dispose()


if __name__ == "__main__":
    anyio.run(main)
