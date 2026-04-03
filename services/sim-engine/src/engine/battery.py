DRAIN_RATES = {
    "scout": 0.003,
    "relay": 0.002,
    "observer": 0.0025,
}

DRAIN_MULTIPLIERS = {
    "transit": 1.0,
    "execute": 1.0,
    "idle": 0.5,
    "return_to_base": 1.0,
    "lost_link": 0.5,
    "emergency_land": 0.0,
    "waiting": 0.3,
    "shadow": 0.8,
    "decoy_run": 1.2,
}


class BatteryModel:
    def __init__(self, asset_class: str, capacity: float = 1.0):
        self.capacity = capacity
        self.charge = capacity
        self.drain_per_tick = DRAIN_RATES.get(asset_class, 0.003)

    def tick(self, state: str) -> float:
        self.charge -= self.drain_per_tick * DRAIN_MULTIPLIERS.get(state, 1.0)
        self.charge = max(0.0, self.charge)
        return self.charge

    @property
    def is_critical(self) -> bool:
        return self.charge < 0.15

    @property
    def is_depleted(self) -> bool:
        return self.charge <= 0.0
