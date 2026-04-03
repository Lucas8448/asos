import pytest
from src.engine.battery import BatteryModel
from src.engine.comms import CommsModel


def test_battery_drain_scout():
    b = BatteryModel("scout", capacity=1.0)
    for _ in range(10):
        b.tick("transit")
    assert abs(b.charge - (1.0 - 0.003 * 10)) < 1e-9


def test_battery_idle_drains_slower():
    b = BatteryModel("scout", capacity=1.0)
    for _ in range(10):
        b.tick("idle")
    assert abs(b.charge - (1.0 - 0.003 * 0.5 * 10)) < 1e-9


def test_battery_emergency_land_no_drain():
    b = BatteryModel("scout", capacity=1.0)
    for _ in range(10):
        b.tick("emergency_land")
    assert b.charge == 1.0


def test_battery_critical_threshold():
    b = BatteryModel("scout", capacity=1.0)
    b.charge = 0.16
    b.tick("transit")
    assert abs(b.charge - 0.157) < 1e-9
    assert b.is_critical is False
    b.charge = 0.14
    assert b.is_critical is True


def test_battery_depleted():
    b = BatteryModel("scout", capacity=1.0)
    b.charge = 0.001
    b.tick("transit")
    assert b.is_depleted is True
    assert b.charge == 0.0


def test_comms_apply_zone():
    c = CommsModel()
    c.apply_zone(0.9)
    assert abs(c.quality - 0.1) < 1e-9
    assert c.is_lost is False
    c.apply_zone(0.95)
    assert abs(c.quality - 0.05) < 1e-9
    assert c.is_lost is True


def test_comms_recovery():
    c = CommsModel()
    c.apply_zone(0.5)
    assert abs(c.quality - 0.5) < 1e-9
    c.clear_zone()
    c.tick()
    assert abs(c.quality - 0.55) < 1e-9
    c.tick()
    assert abs(c.quality - 0.60) < 1e-9


def test_comms_no_recovery_in_zone():
    c = CommsModel()
    c.apply_zone(0.7)
    assert abs(c.quality - 0.3) < 1e-9
    c.tick()
    assert abs(c.quality - 0.3) < 1e-9
