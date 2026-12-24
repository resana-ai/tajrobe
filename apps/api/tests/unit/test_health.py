import pytest
from httpx import ASGITransport, AsyncClient
from tajrobe_api.main import app


@pytest.mark.asyncio
async def test_health_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/healthz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "tajrobe-api"


@pytest.mark.asyncio
async def test_not_found_problem_details():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/nonexistent-endpoint-12345")
    assert response.status_code == 404
    data = response.json()
    assert "type" in data
    assert "title" in data
    assert data["status"] == 404
