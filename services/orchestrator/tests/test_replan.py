from src.planning.replan import ReplanDecision, ReplanTrigger


def _snap(asset_id: str, state: str = "move", battery: float = 0.8, comms: float = 1.0) -> dict:
    return {
        "id": asset_id,
        "pos": [0.0, 0.0],
        "state": state,
        "battery": battery,
        "comms_quality": comms,
    }


class TestLowBatteryTriggersReplan:
    def test_low_battery_triggers_high_priority(self):
        trigger = ReplanTrigger()
        snapshots = [_snap("a1", battery=0.1), _snap("a2", battery=0.2), _snap("a3", battery=0.25)]
        result = trigger.check("team-1", [], snapshots, current_tick=10)
        assert result.should_replan is True
        assert result.priority == "high"
        assert result.reason == "Team battery critical"


class TestLostLinkTriggersReplan:
    def test_two_lost_link_assets_triggers_medium(self):
        trigger = ReplanTrigger()
        snapshots = [
            _snap("a1", state="lost_link"),
            _snap("a2", state="lost_link"),
            _snap("a3", state="move"),
        ]
        result = trigger.check("team-1", [], snapshots, current_tick=5)
        assert result.should_replan is True
        assert result.priority == "medium"
        assert result.reason == "Multiple assets lost link"


class TestAllExecutingTriggersReplan:
    def test_all_execute_or_idle_triggers_low(self):
        trigger = ReplanTrigger()
        snapshots = [
            _snap("a1", state="execute"),
            _snap("a2", state="idle"),
            _snap("a3", state="execute"),
        ]
        result = trigger.check("team-1", [], snapshots, current_tick=20)
        assert result.should_replan is True
        assert result.priority == "low"
        assert result.reason == "Objectives coverage complete"


class TestHealthyTeamNoReplan:
    def test_healthy_team_does_not_replan(self):
        trigger = ReplanTrigger()
        snapshots = [
            _snap("a1", state="move", battery=0.9),
            _snap("a2", state="move", battery=0.85),
            _snap("a3", state="execute", battery=0.7),
        ]
        result = trigger.check("team-1", [], snapshots, current_tick=1)
        assert result.should_replan is False
        assert result.reason == ""
        assert result.priority == "low"


class TestMultipleConditionsHighestPriorityWins:
    def test_low_battery_plus_lost_link_returns_high(self):
        trigger = ReplanTrigger()
        snapshots = [
            _snap("a1", state="lost_link", battery=0.1),
            _snap("a2", state="lost_link", battery=0.15),
            _snap("a3", state="move", battery=0.2),
        ]
        result = trigger.check("team-1", [], snapshots, current_tick=10)
        assert result.should_replan is True
        assert result.priority == "high"
        assert result.reason == "Team battery critical"
