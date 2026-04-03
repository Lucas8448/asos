import random

from src.engine.gps import GPSModel
from src.engine.asset_agent import AssetAgent


class TestNoDriftAtFullQuality:
    def test_no_drift_at_full_quality(self):
        gps = GPSModel()
        gps.drift_magnitude = 5.0
        rng = random.Random(42)
        pos = (50.0, 50.0)
        for _ in range(100):
            result = gps.apply_drift(pos, 1.0, rng)
            assert result == pos


class TestNoDriftAtHalfQuality:
    def test_no_drift_at_half_quality(self):
        gps = GPSModel()
        gps.drift_magnitude = 5.0
        rng = random.Random(42)
        pos = (50.0, 50.0)
        result = gps.apply_drift(pos, 0.5, rng)
        assert result == pos


class TestDriftAtLowQuality:
    def test_drift_at_low_quality(self):
        gps = GPSModel()
        gps.drift_magnitude = 2.0
        rng = random.Random(42)
        pos = (50.0, 50.0)
        drifted = False
        for _ in range(100):
            result = gps.apply_drift(pos, 0.2, rng)
            if result != pos:
                drifted = True
                break
        assert drifted, "Expected drift at low comms_quality with non-zero drift_magnitude"


class TestDriftMagnitudeIncrements:
    def test_drift_magnitude_increments(self):
        gps = GPSModel()
        for _ in range(10):
            gps.tick_drift(True)
        assert abs(gps.drift_magnitude - 1.0) < 1e-9


class TestDriftMagnitudeResets:
    def test_drift_magnitude_resets(self):
        gps = GPSModel()
        for _ in range(5):
            gps.tick_drift(True)
        assert gps.drift_magnitude > 0.0
        gps.tick_drift(False)
        assert gps.drift_magnitude == 0.0


class TestDriftClampedToBounds:
    def test_drift_clamped_to_bounds(self):
        gps = GPSModel()
        gps.drift_magnitude = 100.0
        rng = random.Random(99)
        pos = (0.0, 0.0)
        for _ in range(200):
            result = gps.apply_drift(pos, 0.0, rng)
            assert 0.0 <= result[0] <= 99.0
            assert 0.0 <= result[1] <= 99.0

        pos_high = (99.0, 99.0)
        for _ in range(200):
            result = gps.apply_drift(pos_high, 0.0, rng)
            assert 0.0 <= result[0] <= 99.0
            assert 0.0 <= result[1] <= 99.0


class TestTelemetryHasReportedPos:
    def test_telemetry_has_reported_pos(self):
        agent = AssetAgent(
            asset_id="scout-1",
            asset_class="scout",
            speed=5.0,
            spawn=(50.0, 50.0),
            team_id="alpha",
        )
        telem = agent.to_telemetry()
        assert "reported_pos" in telem
        assert "x" in telem["reported_pos"]
        assert "y" in telem["reported_pos"]
        assert telem["reported_pos"]["x"] == telem["position"]["x"]
        assert telem["reported_pos"]["y"] == telem["position"]["y"]


class TestResetMethod:
    def test_reset(self):
        gps = GPSModel()
        for _ in range(10):
            gps.tick_drift(True)
        assert gps.drift_magnitude > 0.0
        gps.reset()
        assert gps.drift_magnitude == 0.0


class TestSnapshotHasReportedPos:
    def test_snapshot_has_reported_pos(self):
        agent = AssetAgent(
            asset_id="scout-2",
            asset_class="scout",
            speed=5.0,
            spawn=(25.0, 25.0),
            team_id="bravo",
        )
        snap = agent.to_snapshot()
        assert snap.reported_pos is not None
        assert snap.reported_pos == snap.pos
