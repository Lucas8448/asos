import random


class GPSModel:
    def __init__(self) -> None:
        self.drift_magnitude: float = 0.0

    def apply_drift(
        self,
        pos: tuple[float, float],
        comms_quality: float,
        rng: random.Random,
    ) -> tuple[float, float]:
        if comms_quality >= 0.5:
            return pos
        sigma = self.drift_magnitude * (1.0 - comms_quality)
        dx = rng.gauss(0.0, sigma) if sigma > 0.0 else 0.0
        dy = rng.gauss(0.0, sigma) if sigma > 0.0 else 0.0
        x = max(0.0, min(99.0, pos[0] + dx))
        y = max(0.0, min(99.0, pos[1] + dy))
        return (x, y)

    def tick_drift(self, is_lost_link: bool) -> None:
        if is_lost_link:
            self.drift_magnitude = round(self.drift_magnitude + 0.1, 10)
        else:
            self.drift_magnitude = 0.0

    def reset(self) -> None:
        self.drift_magnitude = 0.0
