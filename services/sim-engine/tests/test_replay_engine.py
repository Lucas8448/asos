import httpx
import pytest
from httpx import ASGITransport

import src.replay.db as replay_db
from src.replay.replay_engine import ReplayEngine


@pytest.fixture(autouse=True)
def _isolated_duckdb(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test.duckdb")
    replay_db._conn = None
    monkeypatch.setattr(
        "src.replay.db.settings", type("S", (), {"duckdb_path": db_path})()
    )
    yield
    if replay_db._conn is not None:
        replay_db._conn.close()
        replay_db._conn = None


def _insert_frames(mission_id: str, count: int):
    writer = replay_db.ReplayFrameWriter()
    for i in range(count):
        writer.write_frame(
            {
                "frame_id": f"f{i}",
                "mission_id": mission_id,
                "tick": i,
                "assets_snapshot": {"count": i},
                "teams_snapshot": {"team": "alpha"},
                "contacts_snapshot": {"contacts": []},
                "timestamp": f"2026-01-01T00:00:0{i % 10}",
            }
        )


def test_start_replay_creates_session():
    engine = ReplayEngine()
    session = engine.start_replay("m1")
    assert session.session_id
    assert session.mission_id == "m1"
    assert session.speed == 1.0
    assert session.paused is False
    assert session.deterministic is True
    assert session.current_tick == 0


def test_start_replay_counts_frames():
    _insert_frames("m1", 5)
    engine = ReplayEngine()
    session = engine.start_replay("m1")
    assert session.total_frames == 5


def test_get_frame():
    _insert_frames("m1", 3)
    engine = ReplayEngine()
    session = engine.start_replay("m1")
    frame = engine.get_frame(session.session_id, 1)
    assert frame is not None
    assert frame["tick"] == 1
    assert frame["mission_id"] == "m1"
    assert frame["assets_snapshot"]["count"] == 1


def test_get_frame_not_found():
    _insert_frames("m1", 3)
    engine = ReplayEngine()
    session = engine.start_replay("m1")
    frame = engine.get_frame(session.session_id, 999)
    assert frame is None


def test_pause_resume():
    engine = ReplayEngine()
    session = engine.start_replay("m1")

    assert engine.pause(session.session_id) is True
    assert engine.get_session(session.session_id).paused is True

    assert engine.resume(session.session_id) is True
    assert engine.get_session(session.session_id).paused is False


def test_seek():
    engine = ReplayEngine()
    session = engine.start_replay("m1")
    assert engine.seek(session.session_id, 42) is True
    assert engine.get_session(session.session_id).current_tick == 42


def test_seek_unknown_session():
    engine = ReplayEngine()
    assert engine.seek("nonexistent", 10) is False


def test_get_frames_range():
    _insert_frames("m1", 10)
    engine = ReplayEngine()
    frames = engine.get_frames_range("m1", from_tick=2, to_tick=5)
    assert len(frames) == 4
    assert frames[0]["tick"] == 2
    assert frames[-1]["tick"] == 5


@pytest.mark.asyncio
async def test_run_replay_endpoint():
    _insert_frames("m1", 3)
    from src.main import app

    async with httpx.AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.post(
            "/api/v1/replay/run",
            json={"mission_id": "m1", "speed": 2.0},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert data["mission_id"] == "m1"
    assert data["total_frames"] == 3
    assert data["deterministic"] is True
    assert "session_id" in data


@pytest.mark.asyncio
async def test_pause_endpoint():
    _insert_frames("m1", 1)
    from src.main import app

    async with httpx.AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        run_resp = await client.post(
            "/api/v1/replay/run", json={"mission_id": "m1"}
        )
        session_id = run_resp.json()["session_id"]

        pause_resp = await client.post(f"/api/v1/replay/{session_id}/pause")
    assert pause_resp.status_code == 200
    assert pause_resp.json()["status"] == "paused"


@pytest.mark.asyncio
async def test_status_endpoint():
    _insert_frames("m1", 2)
    from src.main import app

    async with httpx.AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        run_resp = await client.post(
            "/api/v1/replay/run", json={"mission_id": "m1"}
        )
        session_id = run_resp.json()["session_id"]

        status_resp = await client.get(f"/api/v1/replay/{session_id}/status")
    assert status_resp.status_code == 200
    data = status_resp.json()
    assert data["session_id"] == session_id
    assert data["mission_id"] == "m1"
    assert data["total_frames"] == 2
    assert data["paused"] is False
    assert data["deterministic"] is True
