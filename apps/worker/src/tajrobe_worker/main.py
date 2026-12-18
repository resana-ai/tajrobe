"""Everything Tajrobe does on a clock (``python -m tajrobe_worker.main``)."""

import asyncio
import logging
import signal
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from tajrobe_api.database import async_session_factory, close_db
from tajrobe_api.events import open_work
from tajrobe_api.events.consumer import handle
from tajrobe_api.events.outbox import OpenWork, OutboxEvent
from tajrobe_api.models import AgentCall, SessionBooking, Upload
from tajrobe_api.services.booking_service import BookingService
from tajrobe_api.services.core_client import CoreError, get_core_client
from tajrobe_api.services.dsr_service import DSRService
from tajrobe_api.services.office_hour_service import OfficeHourService
from tajrobe_api.services.question_service import QuestionService
from tajrobe_api.services.reminders import ReminderService
from tajrobe_api.services.session_service import SessionService
from tajrobe_api.services.waiting_service import WaitingService

logger = logging.getLogger("tajrobe_worker")
KEEP_ATTACHMENTS = timedelta(days=7)
OVER = [
    "completed",
    "settled",
    "cancelled",
    "expired",
    "mentee_no_show",
    "mentor_no_show",
]


async def purge_attachments(session: AsyncSession) -> int:
    """A week after a session is over, delete the files that were attached to it, in Core too."""
    rows = await session.scalars(
        select(SessionBooking)
        .where(SessionBooking.end_time_utc <= datetime.now(UTC) - KEEP_ATTACHMENTS)
        .where(SessionBooking.status.in_(OVER))
    )
    purged = 0
    for booking in rows.all():
        if not booking.pre_session_files:
            continue
        files = [item["file_id"] for item in booking.pre_session_files]
        try:
            for file_id in files:
                await get_core_client().delete_file(file_id)
        except CoreError as exc:
            # it stays for the next round, and the other sessions' files go on
            logger.error("attachments not deleted: session=%s status=%s", booking.id, exc.status)
            continue
        for file_id in files:
            if upload := await session.get(Upload, file_id):
                await session.delete(upload)
        purged += len(files)
        booking.pre_session_files = []
        await session.commit()
    return purged


async def forget_agent_calls(session: AsyncSession) -> int:
    """An agent asks for the result of a call again within minutes; after a day nobody does."""
    old = AgentCall.created_at < datetime.now(UTC) - timedelta(days=1)
    gone = await session.scalars(delete(AgentCall).where(old).returning(AgentCall.id))
    count = len(gone.all())
    await session.commit()
    return count


async def retry_open_work(session: AsyncSession) -> int:
    done = 0
    while await open_work.retry_next(async_session_factory, handle):
        done += 1
    for model in (OutboxEvent, OpenWork):  # refused for good, and long seen
        old = model.refused_at < datetime.now(UTC) - timedelta(days=90)
        await session.execute(delete(model).where(old))
    await session.commit()
    return done


type Job = Callable[[AsyncSession], Awaitable[int]]
JOBS: dict[str, Job] = {
    "unpaid sessions": lambda s: BookingService(s).expire_unpaid(),
    "reminders": lambda s: ReminderService(s).send(),
    "waiting lists": lambda s: WaitingService(s).tell(),
    "finished sessions": lambda s: SessionService(s).close_finished(),
    "settlements": lambda s: SessionService(s).settle(),
    "questions": lambda s: QuestionService(s).expire(),
    "transcripts": lambda s: QuestionService(s).transcribe_waiting(),
    "group sessions": lambda s: OfficeHourService(s).sweep(),
    "attachments": purge_attachments,
    "open work": retry_open_work,
    "agent calls": forget_agent_calls,
    "deletions": lambda s: DSRService(s).finish_waiting(),
}


async def run_once(
    factory: async_sessionmaker[AsyncSession] = async_session_factory,
) -> dict[str, int | None]:
    """Run every job in its own session. One failing (``None``) does not stop the others."""
    done: dict[str, int | None] = {}
    for name, job in JOBS.items():
        try:
            async with factory() as session:
                done[name] = await job(session)
        except Exception:
            logger.exception("job failed: %s", name)
            done[name] = None
    if any(done.values()):
        logger.info("jobs: %s", {k: v for k, v in done.items() if v})
    return done


async def main(interval: float = 60) -> None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, stop.set)
    while not stop.is_set():
        await run_once()
        try:
            await asyncio.wait_for(stop.wait(), interval)
        except TimeoutError:
            continue
    await close_db()


if __name__ == "__main__":
    asyncio.run(main())
