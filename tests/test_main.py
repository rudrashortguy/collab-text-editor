import pytest
from httpx import AsyncClient, ASGITransport
import sys
sys.path.insert(0, "backend")
from main import app, rooms


@pytest.mark.asyncio
async def test_health():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_health_reports_rooms():
    rooms.clear()
    rooms["test"] = {"text": "hello", "clients": set()}
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r = await ac.get("/health")
    assert r.json()["rooms"] == 1
    rooms.clear()
