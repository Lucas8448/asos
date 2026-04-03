import json
from dataclasses import dataclass

from src.replay.db import _get_conn


@dataclass
class MissionKPIs:
    duration: int
    objectives_completed: int
    assets_lost: int
    avg_battery_at_completion: float
    total_fallback_events: int
    avg_comms_quality: float

    def to_dict(self) -> dict:
        return {
            "duration": self.duration,
            "objectives_completed": self.objectives_completed,
            "assets_lost": self.assets_lost,
            "avg_battery_at_completion": round(self.avg_battery_at_completion, 3),
            "total_fallback_events": self.total_fallback_events,
            "avg_comms_quality": round(self.avg_comms_quality, 3),
        }


class MetricsCalculator:
    def mission_kpis(self, mission_id: str) -> MissionKPIs:
        conn = _get_conn()

        result = conn.execute(
            "SELECT COALESCE(MAX(tick), 0) FROM replay_frames WHERE mission_id = ?",
            [mission_id],
        )
        duration = result.fetchone()[0]

        result = conn.execute(
            "SELECT tick, assets_snapshot FROM replay_frames WHERE mission_id = ? ORDER BY tick",
            [mission_id],
        )
        rows = result.fetchall()

        assets_lost: set[str] = set()
        total_battery = 0.0
        total_comms = 0.0
        total_assets = 0
        fallback_assets: set[str] = set()

        for tick_val, snapshot_raw in rows:
            if isinstance(snapshot_raw, str):
                assets = json.loads(snapshot_raw)
            else:
                assets = snapshot_raw if snapshot_raw else []

            if not isinstance(assets, list):
                assets = []

            for asset in assets:
                if isinstance(asset, dict):
                    if asset.get("state") == "emergency_land":
                        assets_lost.add(asset.get("id", ""))
                    if asset.get("state") == "lost_link":
                        fallback_assets.add(asset.get("id", ""))
                    total_battery += float(asset.get("battery", 0))
                    total_comms += float(asset.get("comms_quality", 0))
                    total_assets += 1

        avg_battery = total_battery / total_assets if total_assets > 0 else 0.0
        avg_comms = total_comms / total_assets if total_assets > 0 else 0.0

        fallback_result = conn.execute(
            "SELECT COUNT(*) FROM event_log WHERE mission_id = ? AND event_type = 'fallback_activated'",
            [mission_id],
        )
        fallback_count = fallback_result.fetchone()[0]

        return MissionKPIs(
            duration=duration,
            objectives_completed=0,
            assets_lost=len(assets_lost),
            avg_battery_at_completion=avg_battery,
            total_fallback_events=fallback_count,
            avg_comms_quality=avg_comms,
        )

    def comms_quality_timeseries(self, mission_id: str) -> list[dict]:
        conn = _get_conn()
        result = conn.execute(
            "SELECT tick, assets_snapshot FROM replay_frames WHERE mission_id = ? ORDER BY tick",
            [mission_id],
        )
        ts: list[dict] = []
        for tick_val, snapshot_raw in result.fetchall():
            if isinstance(snapshot_raw, str):
                assets = json.loads(snapshot_raw)
            else:
                assets = snapshot_raw if snapshot_raw else []
            if not isinstance(assets, list):
                assets = []
            qualities = [float(a.get("comms_quality", 1.0)) for a in assets if isinstance(a, dict)]
            avg_q = sum(qualities) / len(qualities) if qualities else 1.0
            ts.append({"tick": tick_val, "avg_quality": round(avg_q, 3)})
        return ts

    def asset_survival_curve(self, mission_id: str) -> list[dict]:
        conn = _get_conn()
        result = conn.execute(
            "SELECT tick, assets_snapshot FROM replay_frames WHERE mission_id = ? ORDER BY tick",
            [mission_id],
        )
        curve: list[dict] = []
        for tick_val, snapshot_raw in result.fetchall():
            if isinstance(snapshot_raw, str):
                assets = json.loads(snapshot_raw)
            else:
                assets = snapshot_raw if snapshot_raw else []
            if not isinstance(assets, list):
                assets = []
            active = sum(1 for a in assets if isinstance(a, dict) and a.get("state") != "emergency_land")
            curve.append({"tick": tick_val, "active_count": active})
        return curve
