import pytest
from httpx import ASGITransport, AsyncClient

from src.engine.degradation_zones import DegradationZoneManager, Rect, SignalDegradationZone
from src.main import app


class TestDegradationZoneManager:
    def _make_manager(self) -> DegradationZoneManager:
        mgr = DegradationZoneManager()
        mgr.add_zone(SignalDegradationZone(
            id="z1", bounds=Rect(0.0, 0.0, 10.0, 10.0), degradation=0.5, active=True
        ))
        mgr.add_zone(SignalDegradationZone(
            id="z2", bounds=Rect(5.0, 5.0, 15.0, 15.0), degradation=0.9, active=True
        ))
        return mgr

    def test_get_degradation_outside_all_zones(self):
        mgr = self._make_manager()
        assert mgr.get_degradation((50.0, 50.0)) == 0.0

    def test_get_degradation_inside_active_zone(self):
        mgr = self._make_manager()
        assert mgr.get_degradation((2.0, 2.0)) == 0.5

    def test_get_degradation_inactive_zone(self):
        mgr = self._make_manager()
        mgr.deactivate("z1")
        assert mgr.get_degradation((2.0, 2.0)) == 0.0

    def test_get_degradation_multiple_zones_returns_max(self):
        mgr = self._make_manager()
        assert mgr.get_degradation((7.0, 7.0)) == 0.9

    def test_activate_deactivate(self):
        mgr = self._make_manager()
        assert mgr.deactivate("z1") is True
        assert mgr.zones["z1"].active is False
        assert mgr.activate("z1") is True
        assert mgr.zones["z1"].active is True

    def test_activate_unknown_zone(self):
        mgr = self._make_manager()
        assert mgr.activate("nonexistent") is False
        assert mgr.deactivate("nonexistent") is False

    def test_list_zones(self):
        mgr = self._make_manager()
        zones = mgr.list_zones()
        assert len(zones) == 2
        assert {z.id for z in zones} == {"z1", "z2"}



@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


async def test_list_zones_endpoint(client):
    resp = await client.get("/api/v1/zones")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) >= 2
    ids = {z["id"] for z in data}
    assert "zone-1" in ids
    assert "zone-2" in ids


async def test_activate_zone_endpoint(client):
    resp = await client.post("/api/v1/zones/zone-1/activate")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "activated"
    assert data["zone_id"] == "zone-1"


async def test_deactivate_zone_endpoint(client):
    resp = await client.post("/api/v1/zones/zone-1/deactivate")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "deactivated"
    assert data["zone_id"] == "zone-1"


async def test_activate_unknown_zone_endpoint(client):
    resp = await client.post("/api/v1/zones/nonexistent/activate")
    assert resp.status_code == 404
