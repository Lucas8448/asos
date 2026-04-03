import pytest
from src.engine.asset_agent import AssetAgent
from src.engine.fallback import FallbackController


class FakeGPS:
    def __init__(self, drift: float):
        self.drift_magnitude = drift


def make_agent(**overrides) -> AssetAgent:
    agent = AssetAgent(
        asset_id=overrides.get("asset_id", "drone-1"),
        asset_class=overrides.get("asset_class", "uav"),
        speed=overrides.get("speed", 2.0),
        spawn=overrides.get("spawn", (10.0, 10.0)),
    )
    if "state" in overrides:
        agent.state = overrides["state"]
    if "drift" in overrides:
        agent.gps = FakeGPS(overrides["drift"])
    if "dropped" in overrides:
        agent.consecutive_dropped_commands = overrides["dropped"]
    return agent


class TestShouldActivate:
    def test_should_activate_on_lost_link(self):
        fc = FallbackController()
        agent = make_agent(state="lost_link")
        assert fc.should_activate(agent) is True

    def test_should_activate_on_high_drift(self):
        fc = FallbackController()
        agent = make_agent(drift=2.0)
        assert fc.should_activate(agent) is True

    def test_should_activate_on_dropped_commands(self):
        fc = FallbackController()
        agent = make_agent(dropped=4)
        assert fc.should_activate(agent) is True

    def test_should_not_activate_healthy(self):
        fc = FallbackController()
        agent = make_agent(state="idle", drift=0.5, dropped=0)
        assert fc.should_activate(agent) is False

    def test_should_not_activate_on_borderline_drift(self):
        fc = FallbackController()
        agent = make_agent(drift=1.5)
        assert fc.should_activate(agent) is False

    def test_should_not_activate_on_exactly_3_drops(self):
        fc = FallbackController()
        agent = make_agent(dropped=3)
        assert fc.should_activate(agent) is False


class TestExecute:
    def test_execute_sets_lost_link(self):
        fc = FallbackController()
        agent = make_agent(state="transit")
        agent.waypoint = (50.0, 50.0)
        fc.execute(agent)
        assert agent.state == "lost_link"
        assert agent.waypoint is None

    def test_execute_returns_fallback_event(self):
        fc = FallbackController()
        agent = make_agent(state="transit", dropped=5)
        result = fc.execute(agent)
        assert result is not None
        assert result["event_type"] == "fallback_activated"
        assert result["asset_id"] == "drone-1"
        assert "position" in result
        assert result["position"]["x"] == 10.0
        assert result["position"]["y"] == 10.0

    def test_execute_returns_none_on_subsequent_ticks(self):
        fc = FallbackController()
        agent = make_agent(state="transit")
        first = fc.execute(agent)
        assert first is not None
        second = fc.execute(agent)
        assert second is None

    def test_orbit_updates_heading(self):
        fc = FallbackController()
        agent = make_agent(state="idle")
        fc.execute(agent)
        assert agent.heading == 12.0
        fc.execute(agent)
        assert agent.heading == 24.0

    def test_orbit_resets_after_30_ticks(self):
        fc = FallbackController()
        agent = make_agent(state="transit")
        for _ in range(30):
            fc.execute(agent)
        assert agent.state == "idle"
        assert agent.waypoint is None
        assert not fc.is_in_fallback("drone-1")

    def test_consecutive_dropped_commands_reset(self):
        fc = FallbackController()
        agent = make_agent(state="transit", dropped=5)
        for _ in range(30):
            fc.execute(agent)
        assert agent.consecutive_dropped_commands == 0

    def test_preserves_pre_lost_link_state(self):
        fc = FallbackController()
        agent = make_agent(state="execute")
        fc.execute(agent)
        assert agent._pre_lost_link_state == "execute"
        assert agent.state == "lost_link"


class TestIsInFallback:
    def test_not_in_fallback_initially(self):
        fc = FallbackController()
        assert fc.is_in_fallback("drone-1") is False

    def test_in_fallback_after_execute(self):
        fc = FallbackController()
        agent = make_agent(state="transit")
        fc.execute(agent)
        assert fc.is_in_fallback("drone-1") is True

    def test_not_in_fallback_after_orbit_complete(self):
        fc = FallbackController()
        agent = make_agent(state="transit")
        for _ in range(30):
            fc.execute(agent)
        assert fc.is_in_fallback("drone-1") is False


class TestGetReason:
    def test_reason_lost_link(self):
        fc = FallbackController()
        agent = make_agent(state="lost_link")
        reason = fc._get_reason(agent)
        assert "lost_link" in reason

    def test_reason_gps_drift(self):
        fc = FallbackController()
        agent = make_agent(drift=2.5)
        reason = fc._get_reason(agent)
        assert "gps_drift=2.5" in reason

    def test_reason_dropped_commands(self):
        fc = FallbackController()
        agent = make_agent(dropped=5)
        reason = fc._get_reason(agent)
        assert "dropped_commands=5" in reason

    def test_reason_multiple(self):
        fc = FallbackController()
        agent = make_agent(state="lost_link", drift=2.0, dropped=4)
        reason = fc._get_reason(agent)
        assert "lost_link" in reason
        assert "gps_drift" in reason
        assert "dropped_commands" in reason


class TestAssetAgentDroppedCounter:
    def test_asset_agent_has_consecutive_dropped_commands(self):
        agent = AssetAgent(
            asset_id="drone-1",
            asset_class="uav",
            speed=2.0,
            spawn=(0.0, 0.0),
        )
        assert agent.consecutive_dropped_commands == 0
