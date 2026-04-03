from src.planning.constraints import FleetConstraintEnforcer


def _make_enforcer() -> FleetConstraintEnforcer:
    return FleetConstraintEnforcer()


class TestCheckReserveSatisfied:
    def test_reserve_satisfied(self):
        enforcer = _make_enforcer()
        allocation = {"alpha": [f"a{i}" for i in range(35)], "bravo": [f"b{i}" for i in range(35)]}
        result = enforcer.check_reserve(allocation, total_assets=100, min_reserve_pct=0.25)
        assert result.satisfied is True
        assert result.reserve_count == 30
        assert result.required == 25

    def test_reserve_not_satisfied(self):
        enforcer = _make_enforcer()
        allocation = {"alpha": [f"a{i}" for i in range(45)], "bravo": [f"b{i}" for i in range(45)]}
        result = enforcer.check_reserve(allocation, total_assets=100, min_reserve_pct=0.25)
        assert result.satisfied is False
        assert result.reserve_count == 10
        assert result.required == 25


class TestCheckZoneViolations:
    def test_violation_detected(self):
        enforcer = _make_enforcer()
        assignments = [{"team_id": "alpha", "asset_id": "a1", "pos": (10.0, 10.0)}]
        zones = [{"id": "z1", "center_x": 10.0, "center_y": 10.0, "radius": 5.0}]
        violations = enforcer.check_zone_violations(assignments, zones)
        assert len(violations) == 1
        assert violations[0].team_id == "alpha"
        assert violations[0].asset_id == "a1"
        assert violations[0].zone_id == "z1"

    def test_no_violation(self):
        enforcer = _make_enforcer()
        assignments = [{"team_id": "alpha", "asset_id": "a1", "pos": (50.0, 50.0)}]
        zones = [{"id": "z1", "center_x": 10.0, "center_y": 10.0, "radius": 5.0}]
        violations = enforcer.check_zone_violations(assignments, zones)
        assert len(violations) == 0


class TestCheckRelayCoverage:
    def test_relay_missing(self):
        enforcer = _make_enforcer()
        teams = [{"id": "alpha", "role": "recon"}]
        allocation = {"alpha": ["a1", "a2"]}
        positions = {"a1": (10.0, 10.0), "a2": (20.0, 20.0)}
        missing = enforcer.check_relay_coverage(teams, allocation, positions)
        assert missing == ["alpha"]

    def test_relay_present(self):
        enforcer = _make_enforcer()
        teams = [{"id": "alpha", "role": "recon"}]
        allocation = {"alpha": ["a1", "relay-1"]}
        positions = {"a1": (10.0, 10.0), "relay-1": (55.0, 55.0)}
        missing = enforcer.check_relay_coverage(teams, allocation, positions)
        assert missing == []
