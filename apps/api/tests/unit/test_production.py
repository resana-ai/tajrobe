"""A deployment with development settings does not start, and no request may be larger than it needs."""

import os
import subprocess
import sys

import pytest
from fastapi import FastAPI, Request
from httpx import ASGITransport, AsyncClient
from tajrobe_api.middleware.body_limit import FILE_LIMIT, LIMIT, BodyLimit

GOOD = {
    "ENVIRONMENT": "production",
    "DATABASE_URL": "postgresql+asyncpg://tajrobe_app:a-real-one@db:5432/tajrobe",
    "TAJROBE_WEB_URL": "https://tajrobe.example.org",
    "TAJROBE_API_URL": "https://api.example.org",
    "CORS_ORIGINS": '["https://tajrobe.example.org"]',
    "CORE_ISSUER": "https://core.example.org",
    "CORE_API_URL": "http://resana-core:8000",
    "CORE_CLIENT_SECRET": "x" * 40,
    "KAFKA_BOOTSTRAP": "kafka:9092",
    "CALENDAR_FEED_SECRET": "y" * 40,
}


def start(tmp_path, **changes: str) -> subprocess.CompletedProcess[str]:
    env = {"PATH": os.environ["PATH"], **GOOD, **changes}
    return subprocess.run(
        [sys.executable, "-c", "import tajrobe_api.config"],
        env=env,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def test_real_settings_start(tmp_path):
    done = start(tmp_path)
    assert done.returncode == 0, done.stderr


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("DATABASE_URL", "postgresql+asyncpg://tajrobe:tajrobe@db:5432/tajrobe"),
        ("TAJROBE_WEB_URL", "http://localhost:3360"),
        ("CORS_ORIGINS", '["*"]'),
        ("CORE_ISSUER", ""),
        ("CORE_API_URL", ""),
        ("CORE_CLIENT_SECRET", "tajrobe-api-dev-secret"),
        ("CORE_CLIENT_SECRET", ""),
        ("KAFKA_BOOTSTRAP", ""),
        ("CALENDAR_FEED_SECRET", "short"),
    ],
)
def test_development_settings_are_refused_by_name(tmp_path, name, value):
    done = start(tmp_path, **{name: value})
    assert done.returncode != 0
    assert name in done.stderr
    assert not value or value.startswith(("http", "[")) or value not in done.stderr
    assert start(tmp_path, ENVIRONMENT="development", **{name: value}).returncode == 0


@pytest.fixture
def small_app():
    app = FastAPI()
    app.add_middleware(BodyLimit)

    @app.post("/{path:path}")
    async def size(path: str, request: Request) -> int:
        return len(await request.body())

    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def chunks(total: int):
    for _ in range(total // 65536 + 1):
        yield b"x" * 65536


@pytest.mark.asyncio
async def test_a_request_may_not_be_larger_than_it_needs(small_app):
    async with small_app as client:
        assert (await client.post("/v1/questions", content=b"x" * 1000)).json() == 1000
        assert (await client.post("/v1/questions", content=b"x" * (LIMIT + 1))).status_code == 413
        assert (await client.post("/v1/questions", content=chunks(LIMIT))).status_code == 413
        assert (await client.post("/v1/files", content=b"x" * (LIMIT + 1))).status_code == 200
        assert (await client.post("/v1/files", content=b"x" * (FILE_LIMIT + 1))).status_code == 413
