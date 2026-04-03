from dataclasses import dataclass, field
import math
import random

from src.engine.gps import GPSModel


@dataclass
class AssetSnapshot:
    id: str
    pos: tuple[float, float]
    asset_class: str
    heading: float = 0.0
    speed: float = 0.0
    battery: float = 1.0
    comms_quality: float = 1.0
    state: str = "idle"
    team_id: str = ""
    reported_pos: tuple[float, float] | None = None


class AssetAgent:
    def __init__(
        self,
        asset_id: str,
        asset_class: str,
        speed: float,
        spawn: tuple[float, float],
        team_id: str = "",
    ):
        self.asset_id = asset_id
        self.asset_class = asset_class
        self.speed = speed
        self.spawn = spawn
        self.team_id = team_id
        self.pos: tuple[float, float] = spawn
        self.state: str = "idle"
        self.heading: float = 0.0
        self.battery: float = 1.0
        self.comms_quality: float = 1.0
        self.waypoint: tuple[float, float] | None = None
        self.lost_link_ticks: int = 0
        self.sensor_contacts: list[str] = []
        self.consecutive_dropped_commands: int = 0
        self._pre_lost_link_state: str = "idle"
        self.gps = GPSModel()
        self.rng = random.Random(hash(asset_id))

    def assign_waypoint(self, wp: tuple[float, float]) -> None:
        self.waypoint = wp
        self.state = "transit"

    def _move_toward(self, target: tuple[float, float]) -> bool:
        dx = target[0] - self.pos[0]
        dy = target[1] - self.pos[1]
        dist = math.sqrt(dx * dx + dy * dy)
        self.heading = math.degrees(math.atan2(dy, dx))
        if dist < 1.0:
            self.pos = target
            return True
        move = min(self.speed, dist)
        self.pos = (self.pos[0] + dx / dist * move, self.pos[1] + dy / dist * move)
        return False

    def tick(self, comms_quality: float = 1.0) -> list[dict]:
        self.comms_quality = comms_quality
        events: list[dict] = []
        old_state = self.state

        if self.state == "idle":
            pass
        elif self.state == "transit":
            if self.waypoint is not None:
                arrived = self._move_toward(self.waypoint)
                if arrived:
                    self.state = "execute"
        elif self.state == "execute":
            events.append(
                {
                    "event_type": "executing",
                    "asset_id": self.asset_id,
                }
            )
        elif self.state == "return_to_base":
            arrived = self._move_toward(self.spawn)
            if arrived:
                self.state = "idle"
                self.waypoint = None
        elif self.state == "lost_link":
            if comms_quality >= 0.1:
                self.state = self._pre_lost_link_state
                self.lost_link_ticks = 0
            else:
                self.lost_link_ticks += 1
                if self.lost_link_ticks >= 3:
                    self.state = "return_to_base"
        elif self.state == "emergency_land":
            pass

        if self.state not in ("lost_link", "emergency_land", "return_to_base"):
            if comms_quality < 0.1:
                self._pre_lost_link_state = self.state
                self.lost_link_ticks += 1
                if self.lost_link_ticks >= 3:
                    self.state = "return_to_base"
                else:
                    self.state = "lost_link"
            else:
                self.lost_link_ticks = 0

        if self.state != old_state:
            events.append(
                {
                    "event_type": "asset_state_changed",
                    "asset_id": self.asset_id,
                    "from_state": old_state,
                    "to_state": self.state,
                }
            )

        self.gps.tick_drift(self.state == "lost_link")

        return events

    def to_snapshot(self) -> AssetSnapshot:
        rp = self.gps.apply_drift(self.pos, self.comms_quality, self.rng)
        return AssetSnapshot(
            id=self.asset_id,
            pos=self.pos,
            asset_class=self.asset_class,
            heading=self.heading,
            speed=self.speed,
            battery=self.battery,
            comms_quality=self.comms_quality,
            state=self.state,
            team_id=self.team_id,
            reported_pos=rp,
        )

    def to_telemetry(self) -> dict:
        rp = self.gps.apply_drift(self.pos, self.comms_quality, self.rng)
        return {
            "event_type": "asset_telemetry",
            "asset_id": self.asset_id,
            "timestamp": 0.0,
            "position": {"x": self.pos[0], "y": self.pos[1]},
            "reported_pos": {"x": rp[0], "y": rp[1]},
            "battery": self.battery,
            "comms_quality": self.comms_quality,
            "state": self.state,
            "heading": self.heading,
            "speed": self.speed,
            "sensor_contacts": list(self.sensor_contacts),
        }
