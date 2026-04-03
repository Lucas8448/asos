from dataclasses import dataclass


@dataclass
class Rect:
    x_min: float
    y_min: float
    x_max: float
    y_max: float


@dataclass
class SignalDegradationZone:
    id: str
    bounds: Rect
    degradation: float  # 0.0-1.0
    active: bool = False


class DegradationZoneManager:
    def __init__(self):
        self.zones: dict[str, SignalDegradationZone] = {}

    def add_zone(self, zone: SignalDegradationZone) -> None:
        self.zones[zone.id] = zone

    def get_degradation(self, pos: tuple[float, float]) -> float:
        """Returns max degradation for position across all active zones. 0.0 if outside all zones."""
        max_deg = 0.0
        x, y = pos
        for zone in self.zones.values():
            if not zone.active:
                continue
            if zone.bounds.x_min <= x <= zone.bounds.x_max and zone.bounds.y_min <= y <= zone.bounds.y_max:
                max_deg = max(max_deg, zone.degradation)
        return max_deg

    def activate(self, zone_id: str) -> bool:
        if zone_id in self.zones:
            self.zones[zone_id].active = True
            return True
        return False

    def deactivate(self, zone_id: str) -> bool:
        if zone_id in self.zones:
            self.zones[zone_id].active = False
            return True
        return False

    def list_zones(self) -> list[SignalDegradationZone]:
        return list(self.zones.values())
