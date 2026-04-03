import random
from dataclasses import dataclass, field


@dataclass
class PacketLossStats:
    packets_sent: int = 0
    packets_dropped: int = 0

    @property
    def drop_rate_pct(self) -> float:
        if self.packets_sent == 0:
            return 0.0
        return round(self.packets_dropped / self.packets_sent * 100, 2)


class PacketLossSimulator:
    def __init__(self):
        self.stats = PacketLossStats()

    def should_drop(self, comms_quality: float, rng: random.Random) -> bool:
        """
        Quadratic drop probability: max(0.0, 1.0 - comms_quality) ** 2
        Returns True if packet should be dropped.
        """
        drop_prob = max(0.0, 1.0 - comms_quality) ** 2
        return rng.random() < drop_prob

    def apply_to_commands(
        self,
        commands: list[dict],
        asset_comms: dict[str, float],
        rng: random.Random,
    ) -> tuple[list[dict], list[dict]]:
        """
        Filters commands based on asset comms quality.
        Returns (delivered_commands, dropped_commands).
        Each command dict must have 'asset_id' key.
        """
        delivered = []
        dropped = []
        for cmd in commands:
            asset_id = cmd.get("asset_id", "")
            quality = asset_comms.get(asset_id, 1.0)
            self.stats.packets_sent += 1
            if self.should_drop(quality, rng):
                self.stats.packets_dropped += 1
                dropped.append(cmd)
            else:
                delivered.append(cmd)
        return delivered, dropped

    def get_stats(self) -> dict:
        return {
            "packets_sent": self.stats.packets_sent,
            "packets_dropped": self.stats.packets_dropped,
            "drop_rate_pct": self.stats.drop_rate_pct,
        }

    def reset_stats(self) -> None:
        self.stats = PacketLossStats()
