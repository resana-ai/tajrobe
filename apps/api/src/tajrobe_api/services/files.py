"""Files a person attaches. Core stores and scans them; Tajrobe checks who may open one."""

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.errors import Problem, not_found
from tajrobe_api.models.upload import Upload
from tajrobe_api.services.core_client import core_id, get_core_client

MAX_BYTES = 10 * 1024 * 1024
DOCUMENTS = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "image/png",
    "image/jpeg",
}
AUDIO = {"audio/webm", "audio/ogg", "audio/mpeg", "audio/mp4", "audio/wav", "audio/x-wav"}


async def store(session: AsyncSession, user_id: str, file: UploadFile) -> Upload:
    kind = (file.content_type or "").split(";")[0].strip().lower()
    if kind not in DOCUMENTS | AUDIO:
        raise Problem(422, "file_type", "Send a PDF, Word file, picture or voice recording")
    data = await file.read(MAX_BYTES + 1)
    if not data or len(data) > MAX_BYTES:
        raise Problem(422, "file_size", "The file must be between 1 byte and 10 MB")
    core = get_core_client()
    name = (file.filename or "file").replace("/", "_")[-200:]
    stored = await core.store_file(
        name=name, content_type=kind, data=data, purpose="tajrobe.attachment"
    )
    if stored.get("scan") == "infected":
        await core.delete_file(str(stored["file_id"]))
        raise Problem(422, "file_infected", "The file did not pass the virus scan")
    upload = Upload(
        file_id=str(stored["file_id"]), user_id=user_id, file_name=name, content_type=kind
    )
    session.add(upload)
    await session.commit()
    return upload


async def owned(
    session: AsyncSession, user_id: str, file_ids: list[str], *, allowed: set[str]
) -> list[Upload]:
    """These uploads, if every one is this person's and of an allowed type."""
    if not file_ids:
        return []
    rows = (await session.scalars(select(Upload).where(Upload.file_id.in_(file_ids)))).all()
    found = {row.file_id: row for row in rows if row.user_id == user_id}
    if any(i not in found for i in file_ids):
        raise not_found("File")
    if any(found[i].content_type not in allowed for i in file_ids):
        raise Problem(422, "file_type", "This kind of file cannot be used here")
    return [found[i] for i in file_ids]


async def link(file_id: str) -> str:
    """A short-lived link, once Core has cleared the file."""
    core = get_core_client()
    info = await core.call("GET", f"/files/{core_id('file_id', file_id)}")
    if info.get("scan_status") == "infected":
        raise Problem(410, "file_infected", "The file did not pass the virus scan")
    return await core.file_url(file_id)
