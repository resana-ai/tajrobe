"""No request may send more than it needs: a file has 10 MB, everything else 1 MB."""

from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

FILES = "/v1/files"
FILE_LIMIT = 10 * 1024 * 1024 + 64 * 1024  # the file and the form around it
LIMIT = 1024 * 1024


class BodyLimit:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        limit = FILE_LIMIT if scope["path"] == FILES else LIMIT
        declared = dict(scope["headers"]).get(b"content-length", b"0")
        if not declared.isdigit() or int(declared) > limit:
            answer = JSONResponse(
                {"type": "about:blank", "title": "The request is too large", "status": 413},
                status_code=413,
                media_type="application/problem+json",
            )
            await answer(scope, receive, send)
            return
        seen = 0

        async def counted() -> Message:
            nonlocal seen
            message = await receive()
            seen += len(message.get("body", b""))
            if seen > limit:  # sent without a length, or with a false one
                raise HTTPException(413, "The request is too large")
            return message

        await self.app(scope, counted, send)
