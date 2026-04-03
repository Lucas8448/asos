import json
import uuid
from dataclasses import dataclass, field

from src.replay.db import _get_conn


@dataclass
class ReplaySession:
    session_id: str
    mission_id: str
    total_frames: int
    current_tick: int = 0
    speed: float = 1.0
    paused: bool = False
    deterministic: bool = True


class ReplayEngine:
    def __init__(self):
        self.sessions: dict[str, ReplaySession] = {}

    def start_replay(self, mission_id: str, speed: float = 1.0) -> ReplaySession:
        conn = _get_conn()
        result = conn.execute(
            "SELECT COUNT(*) FROM replay_frames WHERE mission_id = ?",
            [mission_id],
        )
        total = result.fetchone()[0]

        session_id = str(uuid.uuid4())[:8]
        session = ReplaySession(
            session_id=session_id,
            mission_id=mission_id,
            total_frames=total,
            speed=speed,
        )
        self.sessions[session_id] = session
        return session

    def get_frame(self, session_id: str, tick: int) -> dict | None:
        session = self.sessions.get(session_id)
        if not session:
            return None
        conn = _get_conn()
        result = conn.execute(
            "SELECT * FROM replay_frames WHERE mission_id = ? AND tick = ?",
            [session.mission_id, tick],
        )
        columns = [desc[0] for desc in result.description]
        rows = result.fetchall()
        if not rows:
            return None
        frame = dict(zip(columns, rows[0]))
        for field_name in ("assets_snapshot", "teams_snapshot", "contacts_snapshot"):
            if field_name in frame and isinstance(frame[field_name], str):
                frame[field_name] = json.loads(frame[field_name])
        return frame

    def get_frames_range(
        self, mission_id: str, from_tick: int = 0, to_tick: int = 10000
    ) -> list[dict]:
        conn = _get_conn()
        result = conn.execute(
            "SELECT * FROM replay_frames WHERE mission_id = ? AND tick >= ? AND tick <= ? ORDER BY tick",
            [mission_id, from_tick, to_tick],
        )
        columns = [desc[0] for desc in result.description]
        frames = []
        for row in result.fetchall():
            frame = dict(zip(columns, row))
            for field_name in (
                "assets_snapshot",
                "teams_snapshot",
                "contacts_snapshot",
            ):
                if field_name in frame and isinstance(frame[field_name], str):
                    frame[field_name] = json.loads(frame[field_name])
            frames.append(frame)
        return frames

    def pause(self, session_id: str) -> bool:
        session = self.sessions.get(session_id)
        if not session:
            return False
        session.paused = True
        return True

    def resume(self, session_id: str) -> bool:
        session = self.sessions.get(session_id)
        if not session:
            return False
        session.paused = False
        return True

    def seek(self, session_id: str, tick: int) -> bool:
        session = self.sessions.get(session_id)
        if not session:
            return False
        session.current_tick = tick
        return True

    def get_session(self, session_id: str) -> ReplaySession | None:
        return self.sessions.get(session_id)
