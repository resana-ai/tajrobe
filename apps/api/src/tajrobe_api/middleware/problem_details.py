"""RFC 9457 Problem Details for HTTP APIs middleware and error handlers."""

import logging
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException
from tajrobe_api.services.core_client import CoreError

logger = logging.getLogger("tajrobe.api")


class ProblemDetails(BaseModel):
    """RFC 9457 compliant error response schema."""

    type: str = Field(default="https://tajrobe.resana.ai/problems/internal-error")
    title: str
    code: str | None = None
    status: int
    detail: str | None = None
    instance: str | None = None
    trace_id: str
    invalid_params: list[dict[str, Any]] | None = None


def setup_problem_details(app: FastAPI) -> None:
    """Register custom exception handlers that output application/problem+json."""

    @app.exception_handler(StarletteHTTPException)
    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request, exc: HTTPException | StarletteHTTPException
    ) -> JSONResponse:
        trace_id = str(uuid.uuid4())
        problem = ProblemDetails(
            type=f"https://tajrobe.resana.ai/problems/{exc.status_code}",
            title=exc.detail if isinstance(exc.detail, str) else "HTTP Error",
            code=getattr(exc, "code", None),
            status=exc.status_code,
            detail=str(exc.detail),
            instance=str(request.url.path),
            trace_id=trace_id,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=problem.model_dump(exclude_none=True),
            media_type="application/problem+json",
            headers=getattr(exc, "headers", None),
        )

    @app.exception_handler(CoreError)
    async def core_error_handler(request: Request, exc: CoreError) -> JSONResponse:
        """Core refused (its own words and code) or is down (503). Never a pretend success."""
        refused = 400 <= exc.status < 500 and exc.status not in (401, 429)
        logger.warning("core refused %s: %s %s", request.url.path, exc.status, exc.code)
        problem = ProblemDetails(
            type="https://tajrobe.resana.ai/problems/core",
            title=exc.detail,
            code=(exc.code or "core_refused") if refused else "core_unavailable",
            status=409 if refused else 503,
            detail=exc.detail,
            instance=str(request.url.path),
            trace_id=str(uuid.uuid4()),
        )
        return JSONResponse(
            status_code=problem.status,
            content=problem.model_dump(exclude_none=True),
            media_type="application/problem+json",
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        trace_id = str(uuid.uuid4())
        invalid_params = []
        for error in exc.errors():
            loc = ".".join(str(x) for x in error.get("loc", []))
            invalid_params.append(
                {
                    "name": loc,
                    "reason": error.get("msg", ""),
                }
            )

        problem = ProblemDetails(
            type="https://tajrobe.resana.ai/problems/validation-error",
            title="Request validation failed",
            status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="One or more request parameters failed validation.",
            instance=str(request.url.path),
            trace_id=trace_id,
            invalid_params=invalid_params,
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=problem.model_dump(exclude_none=True),
            media_type="application/problem+json",
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        trace_id = str(uuid.uuid4())
        logger.exception("unhandled error: trace=%s path=%s", trace_id, request.url.path)
        problem = ProblemDetails(
            type="https://tajrobe.resana.ai/problems/internal-server-error",
            title="Internal Server Error",
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred.",
            instance=str(request.url.path),
            trace_id=trace_id,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=problem.model_dump(exclude_none=True),
            media_type="application/problem+json",
        )
