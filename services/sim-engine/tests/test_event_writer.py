import pytest
from httpx import ASGITransport, AsyncClient

import duckdb
import src.replay.db as _replay_db
from src.replay.db import _init_tables, EventLogWriter, ReplayFrameWriter
from src.main import app


@pytest.fixture(autouse=True)
def duckdb_conn(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test.duckdb")
    conn = duckdb.connect(db_path)
    _init_tables(conn)
    monkeypatch.setattr(_replay_db, "_conn", conn)
    yield conn
    conn.close()
    monkeypatch.setattr(_replay_db, "_conn", None)


def _make_event(i: int, mission_id: str = "m1") -> dict:
    return {
        "event_id": f"evt-{i}",
        "mission_id": mission_id,
        "topic": "events",
        "event_type": "asset_moved",
        "entity_id": f"asset-{i}",
        "payload": {"x": i * 10, "y": i * 20},
        "tick": i,
        "timestamp": f"2026-01-01T00:00:{i:02d}",
    }


def _make_frame(i: int, mission_id: str = "m1") -> dict:
    return {
        "frame_id": f"frame-{i}",
        "mission_id": mission_id,
        "tick": i,
        "assets_snapshot": {"assets": [{"id": f"a{i}", "pos": [i, i]}]},
        "teams_snapshot": {"teams": [{"id": "t1"}]},
        "contacts_snapshot": {"contacts": []},
        "timestamp": f"2026-01-01T00:00:{i:02d}",
    }


def test_write_and_query_event():
    writer = EventLogWriter()
    writer.write_event(_make_event(0))
    events = writer.query_events("m1")
    assert len(events) == 1
    assert events[0]["event_id"] == "evt-0"
    assert events[0]["mission_id"] == "m1"
    assert events[0]["tick"] == 0
    assert events[0]["event_type"] == "asset_moved"
    assert events[0]["entity_id"] == "asset-0"


def test_write_and_query_frame():
    writer = ReplayFrameWriter()
    writer.write_frame(_make_frame(0))
    frames = writer.query_frames("m1")
    assert len(frames) == 1
    assert frames[0]["frame_id"] == "frame-0"
    assert frames[0]["mission_id"] == "m1"
    assert frames[0]["tick"] == 0


def test_query_frames_paginated():
    writer = ReplayFrameWriter()
    for i in range(1, 6):
        writer.write_frame(_make_frame(i))

    result = writer.query_frames_paginated("m1", from_tick=2, to_tick=4)
    assert len(result) == 3
    ticks = [r["tick"] for r in result]
    assert ticks == [2, 3, 4]
    assert "assets_snapshot" not in result[0]


def test_get_frame_count():
    writer = ReplayFrameWriter()
    for i in range(7):
        writer.write_frame(_make_frame(i))
    assert writer.get_frame_count("m1") == 7
    assert writer.get_frame_count("nonexistent") == 0


def test_get_full_frame():
    writer = ReplayFrameWriter()
    writer.write_frame(_make_frame(5))
    frame = writer.get_full_frame("m1", 5)
    assert frame is not None
    assert frame["frame_id"] == "frame-5"
    assert frame["tick"] == 5
    assert "assets_snapshot" in frame
    assert "teams_snapshot" in frame
    assert "contacts_snapshot" in frame


def test_get_full_frame_not_found():
    writer = ReplayFrameWriter()
    frame = writer.get_full_frame("m1", 999)
    assert frame is None


async def test_replay_frames_endpoint():
    writer = ReplayFrameWriter()
    for i in range(3):
        writer.write_frame(_make_frame(i))

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/replay/frames", params={"mission_id": "m1"})
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 3
        assert data[0]["tick"] == 0


async def test_replay_frame_count_endpoint():
    writer = ReplayFrameWriter()
    for i in range(4):
        writer.write_frame(_make_frame(i))

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/replay/frames/count", params={"mission_id": "m1"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["count"] == 4


async def test_replay_get_frame_endpoint():
    writer = ReplayFrameWriter()
    writer.write_frame(_make_frame(2))

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/replay/frames/2", params={"mission_id": "m1"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["tick"] == 2

        resp_404 = await client.get("/api/v1/replay/frames/999", params={"mission_id": "m1"})
        assert resp_404.status_code == 404
