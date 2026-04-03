import math
import random
from dataclasses import dataclass, field


@dataclass
class Contact:
    id: str
    pos: tuple[float, float]
    asset_class: str
    confidence: float = 1.0


SENSOR_DEFAULTS = {
    "scout": {"range_cells": 8, "fov_degrees": 60},
    "relay": {"range_cells": 4, "fov_degrees": 360},
    "observer": {"range_cells": 12, "fov_degrees": 45},
}


class SensorModel:
    def __init__(self, range_cells: int, fov_degrees: float):
        self.range_cells = range_cells
        self.fov_degrees = fov_degrees

    @classmethod
    def from_class(cls, asset_class: str) -> "SensorModel":
        params = SENSOR_DEFAULTS.get(asset_class, SENSOR_DEFAULTS["scout"])
        return cls(range_cells=params["range_cells"], fov_degrees=params["fov_degrees"])

    def get_contacts(
        self,
        agent_pos: tuple[float, float],
        agent_heading: float,
        targets: list,
        comms_quality: float = 1.0,
        rng: random.Random | None = None,
    ) -> list[Contact]:
        ax, ay = agent_pos
        contacts = []
        confidence = 1.0 if comms_quality >= 0.5 else 0.5

        for target in targets:
            tx, ty = target.pos
            distance = math.sqrt((tx - ax) ** 2 + (ty - ay) ** 2)

            if distance > self.range_cells:
                continue

            if self.fov_degrees < 360:
                angle_to_target = math.degrees(math.atan2(ty - ay, tx - ax))
                if not self._angle_in_fov(agent_heading, angle_to_target):
                    continue

            if comms_quality < 0.5 and rng is not None:
                if rng.random() < 0.3:
                    continue

            contacts.append(Contact(id=target.id, pos=target.pos, asset_class=target.asset_class, confidence=confidence))

        return contacts

    def _angle_in_fov(self, agent_heading: float, angle_to_target: float) -> bool:
        diff = (angle_to_target - agent_heading + 180) % 360 - 180
        return abs(diff) <= self.fov_degrees / 2
