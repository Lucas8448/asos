import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from httpx import ASGITransport, AsyncClient

from src.engine.sim_loop import SimLoop
from src.main import app
from src.api.sim import sim_loop


@pytest.mark.asyncio
async def test_sim_loop_instantiation():
    loop = SimLoop()
    assert loop.running is False
    assert loop.tick == 0
    assert loop.producer is None
    assert loop.asset_positions == {}
    assert loop.asset_states == {}


@pytest.mark.asyncio
async def test_get_status_when_not_running():
    loop = SimLoop()
    status = await loop.get_status()
    assert status["tick"] == 0
    assert status["running"] is False
    assert status["asset_count"] == 0
    assert "seed" in status


@pytest.mark.asyncio
async def test_start_stop_lifecycle():
    loop = SimLoop()
    mock_producer = AsyncMock()
    with patch("src.engine.sim_loop.AIOKafkaProducer", return_value=mock_producer):
        await loop.start()
        assert loop.running is True
        mock_producer.start.assert_awaited_once()

        await loop.stop()
        assert loop.running is False
        mock_producer.stop.assert_awaited_once()


@pytest.mark.asyncio
async def test_start_loads_assets_from_db(client):
    await client.post("/api/v1/assets", json={"name": "Scout-1", "asset_class": "scout"})
    await client.post("/api/v1/assets", json={"name": "Relay-1", "asset_class": "relay"})

    loop = SimLoop()
    mock_producer = AsyncMock()
    with patch("src.engine.sim_loop.AIOKafkaProducer", return_value=mock_producer):
        await loop.start()
        assert loop.running is True
        assert len(loop.asset_positions) == 2
        assert len(loop.asset_states) == 2
        for state in loop.asset_states.values():
            assert state == "idle"
        await loop.stop()


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_sim_status_endpoint(client):
    sim_loop.running = False
    sim_loop.tick = 0
    sim_loop.asset_positions = {}
    sim_loop.asset_states = {}
    sim_loop.producer = None

    resp = await client.get("/api/v1/sim/status")
    assert resp.status_code == 200
    data = resp.json()
    assert data["running"] is False
    assert data["tick"] == 0


@pytest.mark.asyncio
async def test_sim_start_endpoint(client):
    sim_loop.running = False
    sim_loop.tick = 0
    sim_loop.asset_positions = {}
    sim_loop.asset_states = {}
    sim_loop.producer = None

    mock_producer = AsyncMock()
    with patch("src.engine.sim_loop.AIOKafkaProducer", return_value=mock_producer):
        resp = await client.post("/api/v1/sim/start")
        assert resp.status_code == 200
        assert resp.json()["status"] == "started"
        assert sim_loop.running is True

        await sim_loop.stop()


@pytest.mark.asyncio
async def test_sim_start_twice_returns_409(client):
    sim_loop.running = False
    sim_loop.tick = 0
    sim_loop.asset_positions = {}
    sim_loop.asset_states = {}
    sim_loop.producer = None

    mock_producer = AsyncMock()
    with patch("src.engine.sim_loop.AIOKafkaProducer", return_value=mock_producer):
        resp1 = await client.post("/api/v1/sim/start")
        assert resp1.status_code == 200

        resp2 = await client.post("/api/v1/sim/start")
        assert resp2.status_code == 409
        assert resp2.json()["detail"] == "Simulation already running"

        await sim_loop.stop()
