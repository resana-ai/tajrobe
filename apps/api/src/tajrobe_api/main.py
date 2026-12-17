"""Tajrobe's API and MCP server."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from tajrobe_api.config import settings
from tajrobe_api.database import async_session_factory, close_db
from tajrobe_api.errors import Problem
from tajrobe_api.events import open_work
from tajrobe_api.mcp.server import build_mcp
from tajrobe_api.middleware.body_limit import BodyLimit
from tajrobe_api.middleware.problem_details import setup_problem_details
from tajrobe_api.routers import (
    agent_review,
    availability,
    bookings,
    me,
    mentor_dashboard,
    mentors,
    office_hours,
    questions,
    trust,
)

mcp_server, mcp_app = build_mcp(async_session_factory)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    """The schema comes from Alembic, and sample data only from ``python -m tajrobe_api.scripts.seed``."""
    async with mcp_server.session_manager.run():
        yield
    await close_db()


app = FastAPI(
    title="Tajrobe API",
    version="1.0.0",
    description="Mentors, sessions, short questions and group sessions.",
    openapi_url="/v1/openapi.json",
    lifespan=lifespan,
)
app.add_middleware(BodyLimit)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
setup_problem_details(app)

# /v1/mentors/me… must be matched before /v1/mentors/{mentor_id}
for module in (
    agent_review,
    me,
    mentor_dashboard,
    availability,
    mentors,
    bookings,
    questions,
    office_hours,
    trust,
):
    app.include_router(module.router)
app.mount("/mcp", mcp_app)

if not isinstance(trace.get_tracer_provider(), TracerProvider):
    trace.set_tracer_provider(TracerProvider())
FastAPIInstrumentor.instrument_app(app)


@app.get("/metrics", include_in_schema=False)
async def metrics() -> Response:
    try:
        async with async_session_factory() as session:
            waiting = await open_work.measure(session)
    except OSError, SQLAlchemyError:
        waiting = ""  # an alert fires when these are missing
    return Response(content=generate_latest() + waiting.encode(), media_type=CONTENT_TYPE_LATEST)


@app.get("/healthz", tags=["Health"])
@app.get("/v1/health", tags=["Health"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "tajrobe-api"}


@app.get("/readyz", tags=["Health"])
async def ready() -> dict[str, str]:
    """Ready means the database answers."""
    try:
        async with async_session_factory() as session:
            await session.execute(text("SELECT 1"))
    except Exception as exc:
        raise Problem(503, "database_unavailable", "The database is unavailable") from exc
    return {"status": "ready"}
