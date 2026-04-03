import json
from src.replay.db import _get_conn

class MissionExporter:
    def export_json(self, mission_id: str) -> list[dict]:
        conn = _get_conn()
        result = conn.execute(
            "SELECT * FROM replay_frames WHERE mission_id = ? ORDER BY tick",
            [mission_id],
        )
        columns = [desc[0] for desc in result.description]
        frames = []
        for row in result.fetchall():
            frame = dict(zip(columns, row))
            # Ensure JSON fields are parsed
            for field in ["assets_snapshot", "teams_snapshot", "contacts_snapshot"]:
                if isinstance(frame.get(field), str):
                    try:
                        frame[field] = json.loads(frame[field])
                    except (json.JSONDecodeError, TypeError):
                        pass
            frames.append(frame)
        return frames
