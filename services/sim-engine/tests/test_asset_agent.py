import math

from src.engine.asset_agent import AssetAgent, AssetSnapshot
from src.engine.asset_manager import AssetManager


def _make_scout(spawn: tuple[float, float] = (0.0, 0.0)) -> AssetAgent:
    return AssetAgent(
        asset_id="scout-1",
        asset_class="scout",
        speed=5.0,
        spawn=spawn,
        team_id="alpha",
    )


class TestIdleStaysAtSpawn:
    def test_idle_stays_at_spawn(self):
        agent = _make_scout(spawn=(10.0, 20.0))
        events = agent.tick()
        assert agent.pos == (10.0, 20.0)
        assert agent.state == "idle"
        assert events == []


class TestAssignWaypointTransitionsToTransit:
    def test_assign_waypoint_transitions_to_transit(self):
        agent = _make_scout()
        agent.assign_waypoint((50.0, 50.0))
        assert agent.state == "transit"
        assert agent.waypoint == (50.0, 50.0)


class TestTransitMovesTowardWaypoint:
    def test_transit_moves_toward_waypoint(self):
        agent = _make_scout(spawn=(0.0, 0.0))
        agent.assign_waypoint((50.0, 0.0))
        agent.tick()
        assert agent.pos[0] > 0.0
        assert agent.pos[1] == 0.0
        old_x = agent.pos[0]
        agent.tick()
        assert agent.pos[0] > old_x


class TestTransitToExecuteOnArrival:
    def test_transit_to_execute_on_arrival(self):
        agent = _make_scout(spawn=(0.0, 0.0))
        agent.assign_waypoint((10.0, 0.0))
        for _ in range(20):
            agent.tick()
            if agent.state == "execute":
                break
        assert agent.state == "execute"
        assert agent.pos == (10.0, 0.0)


class TestLostLinkAfterLowComms:
    def test_lost_link_after_low_comms(self):
        agent = _make_scout()
        agent.assign_waypoint((50.0, 0.0))
        agent.tick(comms_quality=1.0)
        assert agent.state == "transit"

        events = agent.tick(comms_quality=0.0)
        assert agent.state == "lost_link"
        state_events = [e for e in events if e["event_type"] == "asset_state_changed"]
        assert len(state_events) == 1
        assert state_events[0]["from_state"] == "transit"
        assert state_events[0]["to_state"] == "lost_link"

        agent.tick(comms_quality=0.0)
        agent.tick(comms_quality=0.0)
        assert agent.state == "return_to_base"


class TestReturnToBaseReachesSpawn:
    def test_return_to_base_reaches_spawn(self):
        agent = _make_scout(spawn=(0.0, 0.0))
        agent.pos = (20.0, 0.0)
        agent.state = "return_to_base"
        for _ in range(50):
            agent.tick()
            if agent.state == "idle":
                break
        assert agent.state == "idle"
        assert agent.pos == (0.0, 0.0)
        assert agent.waypoint is None


class TestAssetManagerStep:
    def test_asset_manager_step(self):
        mgr = AssetManager()
        a1 = AssetAgent("s1", "scout", 5.0, (0.0, 0.0), "alpha")
        a2 = AssetAgent("r1", "relay", 3.0, (10.0, 10.0), "alpha")
        a3 = AssetAgent("o1", "observer", 2.0, (20.0, 20.0), "bravo")
        mgr.add_agent(a1)
        mgr.add_agent(a2)
        mgr.add_agent(a3)

        a1.assign_waypoint((50.0, 0.0))
        a2.assign_waypoint((30.0, 30.0))

        events = mgr.step()
        assert a1.pos[0] > 0.0
        assert a2.pos != (10.0, 10.0)
        assert a3.state == "idle"

        positions = mgr.get_positions()
        assert len(positions) == 3
        assert "s1" in positions
        assert "r1" in positions
        assert "o1" in positions


class TestToSnapshot:
    def test_to_snapshot(self):
        agent = _make_scout(spawn=(5.0, 10.0))
        agent.assign_waypoint((50.0, 50.0))
        agent.tick()
        snap = agent.to_snapshot()
        assert isinstance(snap, AssetSnapshot)
        assert snap.id == "scout-1"
        assert snap.asset_class == "scout"
        assert snap.state == "transit"
        assert snap.team_id == "alpha"
        assert snap.battery == 1.0
        assert snap.pos[0] > 5.0 or snap.pos[1] > 10.0


class TestToTelemetry:
    def test_to_telemetry(self):
        agent = _make_scout(spawn=(3.0, 7.0))
        telem = agent.to_telemetry()
        assert telem["event_type"] == "asset_telemetry"
        assert telem["asset_id"] == "scout-1"
        assert telem["timestamp"] == 0.0
        assert telem["position"] == {"x": 3.0, "y": 7.0}
        assert telem["battery"] == 1.0
        assert telem["comms_quality"] == 1.0
        assert telem["state"] == "idle"
        assert telem["heading"] == 0.0
        assert telem["speed"] == 5.0
        assert telem["sensor_contacts"] == []
