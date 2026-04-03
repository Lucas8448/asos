import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_create_mission(client):
    resp = await client.post("/api/v1/missions", json={"name": "Test Mission", "seed": 42})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Test Mission"
    assert data["seed"] == 42
    assert data["status"] == "draft"
    assert "id" in data


@pytest.mark.asyncio
async def test_list_missions(client):
    await client.post("/api/v1/missions", json={"name": "M1", "seed": 1})
    resp = await client.get("/api/v1/missions")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 1


@pytest.mark.asyncio
async def test_get_mission(client):
    create_resp = await client.post("/api/v1/missions", json={"name": "Fetch Me", "seed": 7})
    mission_id = create_resp.json()["id"]
    resp = await client.get(f"/api/v1/missions/{mission_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Fetch Me"


@pytest.mark.asyncio
async def test_get_mission_not_found(client):
    resp = await client.get("/api/v1/missions/nonexistent-id")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_patch_mission_status(client):
    create_resp = await client.post("/api/v1/missions", json={"name": "Patchable", "seed": 10})
    mission_id = create_resp.json()["id"]
    resp = await client.patch(f"/api/v1/missions/{mission_id}", json={"status": "active"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "active"


@pytest.mark.asyncio
async def test_create_asset(client):
    resp = await client.post("/api/v1/assets", json={"name": "Scout-1", "asset_class": "scout"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Scout-1"
    assert data["asset_class"] == "scout"
    assert data["status"] == "idle"


@pytest.mark.asyncio
async def test_list_assets(client):
    await client.post("/api/v1/assets", json={"name": "A1", "asset_class": "relay"})
    resp = await client.get("/api/v1/assets")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


@pytest.mark.asyncio
async def test_get_asset(client):
    create_resp = await client.post("/api/v1/assets", json={"name": "Fetch-Asset", "asset_class": "observer"})
    asset_id = create_resp.json()["id"]
    resp = await client.get(f"/api/v1/assets/{asset_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Fetch-Asset"


@pytest.mark.asyncio
async def test_patch_asset(client):
    create_resp = await client.post("/api/v1/assets", json={"name": "Patch-Asset", "asset_class": "scout"})
    asset_id = create_resp.json()["id"]
    resp = await client.patch(f"/api/v1/assets/{asset_id}", json={"status": "active"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "active"


@pytest.mark.asyncio
async def test_create_team(client):
    mission_resp = await client.post("/api/v1/missions", json={"name": "Team Test", "seed": 1})
    mission_id = mission_resp.json()["id"]
    resp = await client.post("/api/v1/teams", json={"mission_id": mission_id, "name": "Alpha", "type": "isr"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Alpha"
    assert data["type"] == "isr"


@pytest.mark.asyncio
async def test_list_teams(client):
    mission_resp = await client.post("/api/v1/missions", json={"name": "Team List", "seed": 2})
    mission_id = mission_resp.json()["id"]
    await client.post("/api/v1/teams", json={"mission_id": mission_id, "name": "Bravo", "type": "relay"})
    resp = await client.get("/api/v1/teams")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


@pytest.mark.asyncio
async def test_get_team(client):
    mission_resp = await client.post("/api/v1/missions", json={"name": "Team Get", "seed": 3})
    mission_id = mission_resp.json()["id"]
    create_resp = await client.post("/api/v1/teams", json={"mission_id": mission_id, "name": "Charlie", "type": "decoy"})
    team_id = create_resp.json()["id"]
    resp = await client.get(f"/api/v1/teams/{team_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Charlie"


@pytest.mark.asyncio
async def test_create_objective(client):
    mission_resp = await client.post("/api/v1/missions", json={"name": "Obj Test", "seed": 4})
    mission_id = mission_resp.json()["id"]
    resp = await client.post(
        "/api/v1/objectives",
        json={"mission_id": mission_id, "type": "search_sector", "description": "Search B2-D4"},
    )
    assert resp.status_code == 201
    assert resp.json()["type"] == "search_sector"


@pytest.mark.asyncio
async def test_create_constraint(client):
    mission_resp = await client.post("/api/v1/missions", json={"name": "Con Test", "seed": 5})
    mission_id = mission_resp.json()["id"]
    resp = await client.post(
        "/api/v1/constraints",
        json={"mission_id": mission_id, "type": "battery_reserve", "params_json": '{"min": 0.3}'},
    )
    assert resp.status_code == 201
    assert resp.json()["type"] == "battery_reserve"


@pytest.mark.asyncio
async def test_create_threat_zone(client):
    mission_resp = await client.post("/api/v1/missions", json={"name": "TZ Test", "seed": 6})
    mission_id = mission_resp.json()["id"]
    resp = await client.post(
        "/api/v1/threat-zones",
        json={
            "mission_id": mission_id,
            "type": "exclusion",
            "center_x": 60.0,
            "center_y": 40.0,
            "radius_m": 8.0,
            "intensity": 1.0,
        },
    )
    assert resp.status_code == 201
    assert resp.json()["type"] == "exclusion"
