class CommsModel:
    def __init__(self):
        self.quality: float = 1.0
        self.packet_loss_rate: float = 0.0
        self._zone_degradation: float = 0.0

    def apply_zone(self, degradation: float) -> None:
        self._zone_degradation = degradation
        self.quality = max(0.0, round(1.0 - degradation, 10))
        self.packet_loss_rate = degradation * 0.5

    def clear_zone(self) -> None:
        self._zone_degradation = 0.0

    def tick(self) -> float:
        if self._zone_degradation == 0.0:
            self.quality = min(1.0, self.quality + 0.05)
        else:
            self.quality = max(0.0, 1.0 - self._zone_degradation)
        return self.quality

    @property
    def is_lost(self) -> bool:
        return self.quality < 0.1
