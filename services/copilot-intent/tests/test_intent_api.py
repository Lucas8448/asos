import pytest
from httpx import AsyncClient, ASGITransport
from src.main import app
from src.llm.mock_provider import MockLLMProvider


@pytest.fixture(autouse=True)
def _inject_provider():
    app.state.llm_provider = MockLLMProvider()
    yield


@pytest.mark.asyncio
async def test_parse_intent_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/v1/intent/parse", json={"text": "Search sector B2-D4, maintain relay, keep 30% reserve"})
    assert resp.status_code == 200
    data = resp.json()
    assert "objectives" in data
    assert any(o["type"] == "search" for o in data["objectives"])
    assert any(o["type"] == "relay" for o in data["objectives"])
    assert any(c.get("min_reserve") == 0.3 for c in data.get("constraints", []))
    assert data["confidence"] == 0.95


@pytest.mark.asyncio
async def test_explain_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/v1/explain", json={
            "event": {"id": "e1", "type": "replan", "trigger": "low_battery"},
            "context": {"mission_id": "m1"}
        })
    assert resp.status_code == 200
    data = resp.json()
    assert "text" in data
    assert "Rationale" in data["text"]
    assert "decision_rationale" in data


@pytest.mark.asyncio
async def test_intent_history_empty():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/api/v1/intent/history")
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_intent_history_after_parse():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        await client.post("/api/v1/intent/parse", json={"text": "Search sector A1"})
        await client.post("/api/v1/intent/parse", json={"text": "Monitor zone B2"})
        resp = await client.get("/api/v1/intent/history")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 2
    assert data[0]["text"] == "Monitor zone B2"
    assert data[1]["text"] == "Search sector A1"
    assert "created_at" in data[0]


@pytest.mark.asyncio
async def test_explain_stores_in_db():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/v1/explain", json={
            "event": {"id": "e1", "type": "replan", "trigger": "low_battery"},
            "context": {"mission_id": "m1"}
        })
    assert resp.status_code == 200
    data = resp.json()
    assert data["event_id"] == "e1"
