from dataclasses import dataclass, field


@dataclass
class WorldState:
    tick: int = 0
    mission_id: str = ""
    asset_positions: dict[str, tuple[float, float]] = field(default_factory=dict)
    asset_states: dict[str, str] = field(default_factory=dict)
    contact_positions: dict[str, tuple[float, float]] = field(default_factory=dict)
    active_threat_zones: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "tick": self.tick,
            "mission_id": self.mission_id,
            "asset_positions": {
                k: list(v) for k, v in self.asset_positions.items()
            },
            "asset_states": dict(self.asset_states),
            "contact_positions": {
                k: list(v) for k, v in self.contact_positions.items()
            },
            "active_threat_zones": list(self.active_threat_zones),
        }
