import json
import threading
from datetime import datetime, timezone

import duckdb

from src.config import settings

_lock = threading.Lock()
_conn: duckdb.DuckDBPyConnection | None = None


def _get_conn() -> duckdb.DuckDBPyConnection:
    global _conn
    if _conn is None:
        with _lock:
            if _conn is None:
                _conn = duckdb.connect(settings.duckdb_path)
                _init_tables(_conn)
    return _conn


def _init_tables(conn: duckdb.DuckDBPyConnection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS event_log (
            event_id VARCHAR,
            mission_id VARCHAR,
            topic VARCHAR,
            event_type VARCHAR,
            entity_id VARCHAR,
            payload JSON,
            tick INTEGER,
            timestamp TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_event_log_mission_tick
        ON event_log (mission_id, tick)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS replay_frames (
            frame_id VARCHAR,
            mission_id VARCHAR,
            tick INTEGER,
            assets_snapshot JSON,
            teams_snapshot JSON,
            contacts_snapshot JSON,
            timestamp TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_replay_frames_mission_tick
        ON replay_frames (mission_id, tick)
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS mission_metrics (
            mission_id VARCHAR,
            tick INTEGER,
            asset_count INTEGER,
            assets_alive INTEGER,
            coverage_pct FLOAT,
            relay_uptime FLOAT,
            avg_battery FLOAT,
            timestamp TIMESTAMP
        )
    """)


def init_duckdb() -> duckdb.DuckDBPyConnection:
    return _get_conn()


class EventLogWriter:
    def write_event(self, event: dict) -> None:
        conn = _get_conn()
        conn.execute(
            """
            INSERT INTO event_log (event_id, mission_id, topic, event_type, entity_id, payload, tick, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                event["event_id"],
                event["mission_id"],
                event["topic"],
                event["event_type"],
                event["entity_id"],
                json.dumps(event.get("payload", {})),
                event["tick"],
                event.get("timestamp", datetime.now(timezone.utc).isoformat()),
            ],
        )

    def query_events(self, mission_id: str, limit: int = 100) -> list[dict]:
        conn = _get_conn()
        result = conn.execute(
            "SELECT * FROM event_log WHERE mission_id = ? ORDER BY tick LIMIT ?",
            [mission_id, limit],
        )
        columns = [desc[0] for desc in result.description]
        return [dict(zip(columns, row)) for row in result.fetchall()]


class ReplayFrameWriter:
    def write_frame(self, frame: dict) -> None:
        conn = _get_conn()
        conn.execute(
            """
            INSERT INTO replay_frames (frame_id, mission_id, tick, assets_snapshot, teams_snapshot, contacts_snapshot, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                frame["frame_id"],
                frame["mission_id"],
                frame["tick"],
                json.dumps(frame.get("assets_snapshot", {})),
                json.dumps(frame.get("teams_snapshot", {})),
                json.dumps(frame.get("contacts_snapshot", {})),
                frame.get("timestamp", datetime.now(timezone.utc).isoformat()),
            ],
        )

    def query_frames(self, mission_id: str, limit: int = 100) -> list[dict]:
        conn = _get_conn()
        result = conn.execute(
            "SELECT * FROM replay_frames WHERE mission_id = ? ORDER BY tick LIMIT ?",
            [mission_id, limit],
        )
        columns = [desc[0] for desc in result.description]
        return [dict(zip(columns, row)) for row in result.fetchall()]

    def query_frames_paginated(
        self,
        mission_id: str,
        from_tick: int = 0,
        to_tick: int = 10000,
        limit: int = 100,
    ) -> list[dict]:
        conn = _get_conn()
        result = conn.execute(
            "SELECT frame_id, mission_id, tick, timestamp FROM replay_frames "
            "WHERE mission_id = ? AND tick >= ? AND tick <= ? ORDER BY tick LIMIT ?",
            [mission_id, from_tick, to_tick, limit],
        )
        columns = [desc[0] for desc in result.description]
        return [dict(zip(columns, row)) for row in result.fetchall()]

    def get_frame_count(self, mission_id: str) -> int:
        conn = _get_conn()
        result = conn.execute(
            "SELECT COUNT(*) FROM replay_frames WHERE mission_id = ?",
            [mission_id],
        )
        return result.fetchone()[0]

    def get_full_frame(self, mission_id: str, tick: int) -> dict | None:
        conn = _get_conn()
        result = conn.execute(
            "SELECT * FROM replay_frames WHERE mission_id = ? AND tick = ?",
            [mission_id, tick],
        )
        columns = [desc[0] for desc in result.description]
        rows = result.fetchall()
        if not rows:
            return None
        return dict(zip(columns, rows[0]))
