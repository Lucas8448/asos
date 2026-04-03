import json
import uuid
from datetime import datetime, timezone

import httpx
import pytest
from httpx import ASGITransport

import src.replay.db as replay_db
from src.main import app
from src.replay.metrics import MetricsCalculator


@pytest.fixture(autouse=True)
def _isolated_duckdb(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test.duckdb")
    replay_db._conn = None
    monkeypatch.setattr("src.replay.db.settings", type("S", (), {"duckdb_path": db_path})())
    yield
    if replay_db._conn is not None:
        replay_db._conn.close()
        replay_db._conn = None


def _insert_frame(conn, mission_id, tick, assets):
    conn.execute(
        "INSERT INTO replay_frames VALUES (?, ?, ?, ?, ?, ?, ?)",
        [
            str(uuid.uuid4())[:8],
            mission_id,
            tick,
            json.dumps(assets),
            json.dumps([]),
            json.dumps([]),
            datetime.now(timezone.utc).isoformat(),
        ],
    )


def _insert_event(conn, mission_id, tick, event_type, entity_id=""):
    conn.execute(
        "INSERT INTO event_log VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [
            str(uuid.uuid4())[:8],
            mission_id,
            "events",
            event_type,
            entity_id,
            json.dumps({}),
            tick,
            datetime.now(timezone.utc).isoformat(),
        ],
    )


def _make_asset(asset_id, state="active", battery=80.0, comms_quality=0.9):
    return {
        "id": asset_id,
        "pos": [0.0, 0.0],
        "asset_class": "drone",
        "heading": 0,
        "speed": 10,
        "battery": battery,
        "comms_quality": comms_quality,
        "state": state,
        "team_id": "t1",
        "reported_pos": [0.0, 0.0],
    }


calc = MetricsCalculator()


def test_kpis_empty_mission():
    kpis = calc.mission_kpis("nonexistent")
    assert kpis.duration == 0
    assert kpis.assets_lost == 0
    assert kpis.avg_battery_at_completion == 0.0
    assert kpis.avg_comms_quality == 0.0
    assert kpis.total_fallback_events == 0


def test_kpis_with_frames():
    conn = replay_db._get_conn()
    for tick in range(10):
        _insert_frame(conn, "m1", tick, [
            _make_asset("a1", battery=90.0, comms_quality=0.8),
            _make_asset("a2", battery=70.0, comms_quality=0.6),
        ])

    kpis = calc.mission_kpis("m1")
    assert kpis.duration == 9
    assert kpis.assets_lost == 0
    assert kpis.avg_battery_at_completion == 80.0
    assert kpis.avg_comms_quality == 0.7


def test_assets_lost_counted():
    conn = replay_db._get_conn()
    _insert_frame(conn, "m1", 0, [
        _make_asset("a1", state="active"),
        _make_asset("a2", state="active"),
    ])
    _insert_frame(conn, "m1", 1, [
        _make_asset("a1", state="emergency_land"),
        _make_asset("a2", state="active"),
    ])
    _insert_frame(conn, "m1", 2, [
        _make_asset("a1", state="emergency_land"),
        _make_asset("a2", state="emergency_land"),
    ])

    kpis = calc.mission_kpis("m1")
    assert kpis.assets_lost == 2


def test_fallback_events_counted():
    conn = replay_db._get_conn()
    _insert_frame(conn, "m1", 0, [_make_asset("a1")])
    _insert_event(conn, "m1", 0, "fallback_activated", "a1")
    _insert_event(conn, "m1", 1, "fallback_activated", "a1")
    _insert_event(conn, "m1", 2, "some_other_event", "a1")

    kpis = calc.mission_kpis("m1")
    assert kpis.total_fallback_events == 2


def test_comms_quality_timeseries():
    conn = replay_db._get_conn()
    for tick in range(5):
        _insert_frame(conn, "m1", tick, [
            _make_asset("a1", comms_quality=0.5),
            _make_asset("a2", comms_quality=1.0),
        ])

    ts = calc.comms_quality_timeseries("m1")
    assert len(ts) == 5
    for point in ts:
        assert point["avg_quality"] == 0.75


def test_survival_curve():
    conn = replay_db._get_conn()
    _insert_frame(conn, "m1", 0, [
        _make_asset("a1", state="active"),
        _make_asset("a2", state="active"),
        _make_asset("a3", state="active"),
    ])
    _insert_frame(conn, "m1", 1, [
        _make_asset("a1", state="active"),
        _make_asset("a2", state="emergency_land"),
        _make_asset("a3", state="active"),
    ])
    _insert_frame(conn, "m1", 2, [
        _make_asset("a1", state="emergency_land"),
        _make_asset("a2", state="emergency_land"),
        _make_asset("a3", state="active"),
    ])

    curve = calc.asset_survival_curve("m1")
    assert len(curve) == 3
    assert curve[0]["active_count"] == 3
    assert curve[1]["active_count"] == 2
    assert curve[2]["active_count"] == 1


def test_survival_curve_monotonic():
    conn = replay_db._get_conn()
    _insert_frame(conn, "m1", 0, [
        _make_asset("a1", state="active"),
        _make_asset("a2", state="active"),
    ])
    _insert_frame(conn, "m1", 1, [
        _make_asset("a1", state="emergency_land"),
        _make_asset("a2", state="active"),
    ])
    _insert_frame(conn, "m1", 2, [
        _make_asset("a1", state="emergency_land"),
        _make_asset("a2", state="emergency_land"),
    ])

    curve = calc.asset_survival_curve("m1")
    for i in range(1, len(curve)):
        assert curve[i]["active_count"] <= curve[i - 1]["active_count"]


@pytest.mark.asyncio
async def test_metrics_endpoint():
    conn = replay_db._get_conn()
    _insert_frame(conn, "test-mission", 0, [
        _make_asset("a1", battery=100.0, comms_quality=1.0),
    ])
    _insert_frame(conn, "test-mission", 1, [
        _make_asset("a1", battery=90.0, comms_quality=0.8),
    ])

    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/metrics/test-mission")

    assert resp.status_code == 200
    body = resp.json()
    assert "kpis" in body
    assert "comms_ts" in body
    assert "survival_curve" in body
    assert body["kpis"]["duration"] == 1
    assert len(body["comms_ts"]) == 2
    assert len(body["survival_curve"]) == 2
