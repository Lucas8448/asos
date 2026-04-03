import random

import pytest

from src.engine.packet_loss import PacketLossSimulator, PacketLossStats


class TestShouldDrop:
    def test_should_drop_zero_at_full_quality(self):
        sim = PacketLossSimulator()
        rng = random.Random(42)
        drops = sum(sim.should_drop(1.0, rng) for _ in range(1000))
        assert drops == 0

    def test_should_drop_high_at_low_quality(self):
        sim = PacketLossSimulator()
        rng = random.Random(42)
        drops = sum(sim.should_drop(0.1, rng) for _ in range(1000))
        assert drops > 700

    def test_should_drop_moderate_at_half_quality(self):
        sim = PacketLossSimulator()
        rng = random.Random(42)
        drops = sum(sim.should_drop(0.5, rng) for _ in range(1000))
        assert 150 < drops < 350

    def test_should_drop_all_at_zero_quality(self):
        sim = PacketLossSimulator()
        rng = random.Random(42)
        drops = sum(sim.should_drop(0.0, rng) for _ in range(1000))
        assert drops == 1000


class TestApplyToCommands:
    def _make_cmd(self, asset_id: str) -> dict:
        return {"command_type": "waypoint", "asset_id": asset_id, "target": [50, 50]}

    def test_apply_to_commands_delivers_at_full_quality(self):
        sim = PacketLossSimulator()
        rng = random.Random(42)
        commands = [self._make_cmd("a1") for _ in range(10)]
        asset_comms = {"a1": 1.0}

        delivered, dropped = sim.apply_to_commands(commands, asset_comms, rng)

        assert len(delivered) == 10
        assert len(dropped) == 0

    def test_apply_to_commands_drops_at_low_quality(self):
        sim = PacketLossSimulator()
        rng = random.Random(42)
        commands = [self._make_cmd("a1") for _ in range(100)]
        asset_comms = {"a1": 0.1}

        delivered, dropped = sim.apply_to_commands(commands, asset_comms, rng)

        assert len(dropped) > 50
        assert len(delivered) + len(dropped) == 100

    def test_apply_to_commands_unknown_asset_defaults_full_quality(self):
        sim = PacketLossSimulator()
        rng = random.Random(42)
        commands = [self._make_cmd("unknown") for _ in range(10)]
        asset_comms = {}

        delivered, dropped = sim.apply_to_commands(commands, asset_comms, rng)

        assert len(delivered) == 10
        assert len(dropped) == 0


class TestStats:
    def test_stats_tracking(self):
        sim = PacketLossSimulator()
        rng = random.Random(42)
        commands = [
            {"command_type": "waypoint", "asset_id": "a1", "target": [0, 0]},
            {"command_type": "waypoint", "asset_id": "a2", "target": [1, 1]},
        ]
        asset_comms = {"a1": 1.0, "a2": 0.0}

        sim.apply_to_commands(commands, asset_comms, rng)

        stats = sim.get_stats()
        assert stats["packets_sent"] == 2
        assert stats["packets_dropped"] == 1
        assert stats["drop_rate_pct"] == 50.0

    def test_reset_stats(self):
        sim = PacketLossSimulator()
        rng = random.Random(42)
        commands = [{"command_type": "waypoint", "asset_id": "a1", "target": [0, 0]}]
        asset_comms = {"a1": 0.0}

        sim.apply_to_commands(commands, asset_comms, rng)
        assert sim.get_stats()["packets_sent"] == 1

        sim.reset_stats()

        stats = sim.get_stats()
        assert stats["packets_sent"] == 0
        assert stats["packets_dropped"] == 0
        assert stats["drop_rate_pct"] == 0.0


class TestPacketLossStats:
    def test_drop_rate_pct_zero_when_no_packets(self):
        stats = PacketLossStats()
        assert stats.drop_rate_pct == 0.0
