"""Real PostgreSQL built by the migrations, tokens signed like Core's, and Core itself at the HTTP edge.

Set ``TEST_DATABASE_URL`` to an empty database this suite may wipe.
"""

import json
import os
import time
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import parse_qs

URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+asyncpg://tajrobe:tajrobe@localhost/tajrobe_test"
)
assert "test" in URL.rsplit("/", 1)[1], "refusing to wipe a database that is not a test one"
os.environ.update(
    DATABASE_URL=URL,
    CORE_ISSUER="https://core.test",
    CORE_API_URL="https://core.test",
    CORE_CLIENT_ID="tajrobe-api",
    CORE_CLIENT_SECRET="only-for-tests",
    CALENDAR_FEED_SECRET="only-for-tests",
)

import httpx
import jwt
import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from anyio import to_thread
from cryptography.hazmat.primitives.asymmetric import rsa
from sqlalchemy import text
from tajrobe_api.database import Base, async_session_factory, engine
from tajrobe_api.events.consumer import handle
from tajrobe_api.main import app
from tajrobe_api.scripts.seed import seed_database
from tajrobe_api.security import core_auth
from tajrobe_api.services.core_client import get_core_client

KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
ORG = "org_payer"
PERSON_SCOPES = " ".join(
    f"tajrobe.{s}"
    for s in [
        "mentors:read",
        "bookings:read",
        "bookings:write",
        "questions:read",
        "questions:write",
        "sessions:read",
        "sessions:write",
        "reviews:write",
        "safety:write",
        "mentor:read",
        "mentor:write",
    ]
)
STAFF_SCOPES = "tajrobe.ops:read tajrobe.ops:write"
MARYAM = "usr_maryam_berlin_01"
PAID = "11111111-1111-1111-1111-111111111112"  # Maryam, 60 minutes, 500,000 toman
FREE = "11111111-1111-1111-1111-111111111113"  # Maryam, 15 minutes, free
SARA = "usr_sara_tehran_03"
QUESTION = "33333333-3333-3333-3333-333333333335"  # Sara, free question


def token(sub: str, scope: str = PERSON_SCOPES, key: Any = None, **claims: Any) -> str:
    now = int(time.time())
    body = {
        "iss": "https://core.test",
        "aud": "resana",
        "sub": sub,
        "scope": scope,
        "iat": now,
        "exp": now + 600,
        "name": f"Name of {sub}",
        **claims,
    }
    return jwt.encode(body, key or KEY, algorithm="RS256")


class FakeCore:
    """Answers with the shapes of Core's platform API and remembers what it was asked."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str, Any]] = []
        self.down = False
        self.staff_grant = {"active": True, "sub": "usr_staff", "scope": STAFF_SCOPES}
        self.refuse: dict[str, int] = {}  # path: the status Core answers for good
        self.limits: dict[str, int | None] = {"questions_per_month": 5}
        self.policy = "approval"
        self.answer = '{"summary": "خلاصهٔ جلسه", "action_items": ["رزومه را کوتاه کن"]}'

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path.removeprefix("/platform/v1")
        if self.down:
            return httpx.Response(500)
        if path == "/oauth/token":
            return httpx.Response(200, json={"access_token": "service", "expires_in": 900})
        if path == "/oauth/introspect":
            assert request.headers["authorization"].startswith("Basic ")
            assert parse_qs(request.content.decode()).get("token")
            self.calls.append((request.method, path, None))
            return httpx.Response(200, json=self.staff_grant)
        assert request.headers["authorization"] == "Bearer service"
        kind = request.headers.get("content-type", "")
        body = json.loads(request.content) if kind.startswith("application/json") else None
        self.calls.append((request.method, path, body))
        for start, status in self.refuse.items():
            if path.startswith(start):
                return httpx.Response(status, json={"code": "refused", "detail": "never"})
        return httpx.Response(200, json=self._reply(request.method, path))

    def _reply(self, method: str, path: str) -> Any:
        if path == "/checkout-sessions":
            id_ = f"pay_{uuid.uuid4().hex[:12]}"
            return {"id": id_, "url": f"https://core.test/pay/{id_}", "status": "pending"}
        if path == "/files/direct":
            return {"file_id": f"file_{uuid.uuid4().hex[:12]}", "scan": "clean"}
        if path.endswith("/url"):
            return {"url": "https://files.core.test/signed"}
        if path.startswith("/users/"):
            orgs = [{"id": "org_first", "name": "اول"}, {"id": ORG, "name": "کارگاه"}]
            return {"id": path.removeprefix("/users/"), "name": "نیلوفر", "orgs": orgs}
        return {
            "/entitlements": {"limits": self.limits},
            "/policies/check": {"decision": self.policy},
            "/ai/audio/transcriptions": {"text": "متن پرسش"},
            "/ai/openai/v1/chat/completions": {"choices": [{"message": {"content": self.answer}}]},
        }.get(path, {"id": "apr_1", "status": "ok"})

    def sent(self, path: str) -> list[Any]:
        return [body for _, p, body in self.calls if p == path]


@pytest.fixture(autouse=True)
def core(monkeypatch: pytest.MonkeyPatch) -> FakeCore:
    fake = FakeCore()
    client = get_core_client()
    monkeypatch.setattr(client, "_http", httpx.AsyncClient(transport=httpx.MockTransport(fake)))
    monkeypatch.setattr(client, "_token", "")
    monkeypatch.setattr(core_auth, "signing_key", lambda _: KEY.public_key())

    async def no_wait(_: float) -> None:
        return None

    monkeypatch.setattr("tajrobe_api.services.core_client.anyio.sleep", no_wait)
    return fake


@pytest_asyncio.fixture(scope="session")
async def schema():
    async with engine.begin() as conn:
        await conn.execute(text("DROP SCHEMA public CASCADE"))
        await conn.execute(text("CREATE SCHEMA public"))
    config = Config("apps/api/alembic.ini")
    config.set_main_option("script_location", "apps/api/migrations")
    await to_thread.run_sync(command.upgrade, config, "head")
    yield
    await engine.dispose()


@pytest_asyncio.fixture
async def db(schema):
    """Empty tables and the three sample mentors, whose hours are open every day."""
    names = ", ".join(t.name for t in Base.metadata.sorted_tables)
    async with engine.begin() as conn:
        await conn.execute(text(f"TRUNCATE {names} CASCADE"))
    await seed_database()
    async with async_session_factory() as session:
        yield session


class Api:
    """One person's calls."""

    def __init__(self, sub: str | None, org: str | None = ORG, **claims: Any) -> None:
        self.headers = {"X-Resana-Org": org} if org else {}
        if sub:
            self.headers["Authorization"] = f"Bearer {token(sub, **claims)}"

    async def __call__(
        self, method: str, path: str, body: Any = None, expect: int = 200, **kwargs: Any
    ) -> Any:
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as http:
            r = await http.request(method, path, json=body, headers=self.headers, **kwargs)
        assert r.status_code == expect, f"{method} {path}: {r.status_code} {r.text[:600]}"
        return r.json() if r.content and "json" in r.headers["content-type"] else r


visitor = Api(None)
mentee = Api("usr_mentee")
mentor = Api(MARYAM)
stranger = Api("usr_stranger")
staff = Api("usr_staff", scope=STAFF_SCOPES)


async def slots(mentor_id: str = PAID[:-1] + "1", minutes: int = 60) -> list[str]:
    found = await visitor("GET", f"/v1/mentors/{mentor_id}/availability?duration={minutes}")
    return [s["start_utc"] for s in found["slots"]]


async def book(offering: str = PAID, start: str | None = None, who: Api = mentee) -> dict[str, Any]:
    start = start or (await slots(minutes=60 if offering == PAID else 15))[-1]
    body = {"offering_id": offering, "start_time_utc": start}
    hold = await who("POST", "/v1/holds", body, 201)
    return await who(
        "POST",
        "/v1/bookings",
        {"hold_id": hold["hold_id"], "pre_session_goal": "آماده‌شدن برای مصاحبه"},
        201,
    )


async def core_says(type_: str, id_: str | None = None, **data: Any) -> bool:
    event = {"specversion": "1.0", "id": id_ or uuid.uuid4().hex, "type": type_, "data": data}
    event |= {"source": "resana://core", "subject": "x", "time": datetime.now(UTC).isoformat()}
    return await handle(async_session_factory, json.dumps(event).encode())


async def pay(db: Any, table: str, id_: str, toman: int, **over: Any) -> bool:
    query = text(f"SELECT payment_id FROM {table} WHERE id = :id")
    payment = await db.scalar(query, {"id": id_})
    await db.commit()
    kind = {"session_bookings": "booking", "question_threads": "question", "office_hour_seats": "seat"}[table]
    data = {"payment_id": payment, "org_id": ORG, "product": "tajrobe", "item": f"tajrobe.{kind}"}
    return await core_says("core.invoice.paid", **data | {"amount_irr": toman * 10} | over)


async def shift(db: Any, booking_id: str, **ago: float) -> None:
    """Move a booking so that it started this long ago (negative: starts in the future)."""
    start = datetime.now(UTC) - timedelta(**ago)
    await db.execute(
        text(
            "UPDATE session_bookings SET end_time_utc = CAST(:s AS timestamptz) + (end_time_utc - start_time_utc), "
            "start_time_utc = CAST(:s AS timestamptz) WHERE id = :id"
        ),
        {"s": start, "id": booking_id},
    )
    await db.commit()


async def rows(db: Any, sql: str, **params: Any) -> list[Any]:
    found = (await db.execute(text(sql), params)).mappings().all()
    await db.commit()
    return [dict(r) for r in found]
