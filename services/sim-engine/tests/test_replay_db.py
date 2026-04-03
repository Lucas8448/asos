import pytest

import src.replay.db as replay_db


@pytest.fixture(autouse=True)
def _isolated_duckdb(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test.duckdb")
    replay_db._conn = None
    monkeypatch.setattr("src.replay.db.settings", type("S", (), {"duckdb_path": db_path})())
    yield
    if replay_db._conn is not None:
        replay_db._conn.close()
        replay_db._conn = None


def test_event_log_write_and_query():
    writer = replay_db.EventLogWriter()
    for i in range(5):
        writer.write_event({
            "event_id": f"e{i}",
            "mission_id": "m1",
            "topic": "events",
            "event_type": "asset_moved",
            "entity_id": f"a{i}",
            "payload": {"x": i, "y": i},
            "tick": i,
            "timestamp": f"2026-01-01T00:00:0{i}",
        })
    events = writer.query_events("m1")
    assert len(events) == 5
    assert events[0]["tick"] == 0
    assert events[4]["tick"] == 4


def test_replay_frame_write_and_query():
    writer = replay_db.ReplayFrameWriter()
    for i in range(3):
        writer.write_frame({
            "frame_id": f"f{i}",
            "mission_id": "m1",
            "tick": i,
            "assets_snapshot": {"count": i},
            "teams_snapshot": {},
            "contacts_snapshot": {},
            "timestamp": f"2026-01-01T00:00:0{i}",
        })
    frames = writer.query_frames("m1")
    assert len(frames) == 3
    assert frames[0]["tick"] == 0
    assert frames[2]["tick"] == 2


def test_event_log_empty_query():
    writer = replay_db.EventLogWriter()
    events = writer.query_events("nonexistent")
    assert events == []
