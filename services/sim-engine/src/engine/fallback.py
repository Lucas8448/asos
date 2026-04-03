class FallbackController:
    def __init__(self):
        self.orbit_tick_count: dict[str, int] = {}

    def should_activate(self, agent) -> bool:
        if agent.state == "lost_link":
            return True
        if hasattr(agent, "gps") and agent.gps.drift_magnitude > 1.5:
            return True
        if hasattr(agent, "consecutive_dropped_commands") and agent.consecutive_dropped_commands > 3:
            return True
        return False

    def execute(self, agent) -> dict | None:
        asset_id = agent.asset_id
        newly_activated = asset_id not in self.orbit_tick_count

        if newly_activated:
            agent._pre_lost_link_state = agent.state if agent.state != "lost_link" else agent._pre_lost_link_state
            agent.state = "lost_link"
            agent.waypoint = None
            self.orbit_tick_count[asset_id] = 0

        self.orbit_tick_count[asset_id] += 1
        tick = self.orbit_tick_count[asset_id]
        angle = (tick * 12) % 360
        agent.heading = float(angle)

        if self.orbit_tick_count[asset_id] >= 30:
            agent.state = "idle"
            agent.waypoint = None
            if hasattr(agent, "consecutive_dropped_commands"):
                agent.consecutive_dropped_commands = 0
            del self.orbit_tick_count[asset_id]
            return None

        if newly_activated:
            return {
                "event_type": "fallback_activated",
                "asset_id": asset_id,
                "reason": self._get_reason(agent),
                "position": {"x": agent.pos[0], "y": agent.pos[1]},
            }
        return None

    def _get_reason(self, agent) -> str:
        reasons = []
        if agent.state == "lost_link":
            reasons.append("lost_link")
        if hasattr(agent, "gps") and agent.gps.drift_magnitude > 1.5:
            reasons.append(f"gps_drift={agent.gps.drift_magnitude:.1f}")
        if hasattr(agent, "consecutive_dropped_commands") and agent.consecutive_dropped_commands > 3:
            reasons.append(f"dropped_commands={agent.consecutive_dropped_commands}")
        return ", ".join(reasons) if reasons else "unknown"

    def is_in_fallback(self, asset_id: str) -> bool:
        return asset_id in self.orbit_tick_count
