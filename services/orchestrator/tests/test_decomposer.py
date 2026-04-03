from src.planning.decomposer import MissionDecomposer, MissionPlan, TeamAssignment, ValidationResult


def _make_team(tid: str, x1: float, y1: float, x2: float, y2: float, role: str = "recon") -> dict:
    return {"id": tid, "role": role, "sector": {"x1": x1, "y1": y1, "x2": x2, "y2": y2}}


def _make_objective(oid: str, x1: float, y1: float, x2: float, y2: float, priority: int = 1) -> dict:
    return {"id": oid, "region": {"x1": x1, "y1": y1, "x2": x2, "y2": y2}, "priority": priority}


def _make_asset(aid: str, pos: tuple[float, float], battery: float = 80.0, asset_class: str = "scout", state: str = "idle") -> dict:
    return {"id": aid, "pos": pos, "asset_class": asset_class, "battery": battery, "state": state}


def _make_constraint(cid: str, ctype: str, params: dict, is_hard: bool = True) -> dict:
    return {"id": cid, "type": ctype, "params": params, "is_hard": is_hard}


class TestDecompose:
    def test_4_objectives_into_3_teams_all_assigned(self):
        decomposer = MissionDecomposer()
        mission = {"id": "m1", "name": "Test Mission", "status": "planning"}
        teams = [
            _make_team("t1", 0, 0, 10, 10, role="relay"),
            _make_team("t2", 10, 0, 20, 10),
            _make_team("t3", 0, 10, 10, 20),
        ]
        objectives = [
            _make_objective("o1", 1, 1, 3, 3),
            _make_objective("o2", 11, 1, 13, 3),
            _make_objective("o3", 1, 11, 3, 13),
            _make_objective("o4", 12, 1, 14, 3),
        ]
        constraints: list[dict] = []
        assets = [
            _make_asset("a1", (5, 5), 90),
            _make_asset("a2", (15, 5), 85),
            _make_asset("a3", (5, 15), 80),
            _make_asset("a4", (15, 5), 75),
        ]

        plan = decomposer.decompose(mission, teams, objectives, constraints, assets)

        assert plan.mission_id == "m1"
        assert len(plan.unassigned_objectives) == 0

        all_assigned_objectives = []
        for ta in plan.team_assignments:
            all_assigned_objectives.extend(ta.objective_ids)
        assert sorted(all_assigned_objectives) == ["o1", "o2", "o3", "o4"]

    def test_objective_in_no_fly_zone_is_unassigned(self):
        decomposer = MissionDecomposer()
        mission = {"id": "m2", "name": "NFZ Mission", "status": "planning"}
        teams = [
            _make_team("t1", 0, 0, 20, 20, role="relay"),
        ]
        objectives = [
            _make_objective("o1", 1, 1, 3, 3),
            _make_objective("o2", 9, 9, 11, 11),
        ]
        constraints = [
            _make_constraint("c1", "no_fly", {"center_x": 10.0, "center_y": 10.0, "radius": 2.0}),
        ]
        assets = [
            _make_asset("a1", (5, 5), 90),
            _make_asset("a2", (15, 15), 85),
        ]

        plan = decomposer.decompose(mission, teams, objectives, constraints, assets)

        assert "o2" in plan.unassigned_objectives
        assert "o1" not in plan.unassigned_objectives

    def test_battery_reserve_reduces_assigned_assets(self):
        decomposer = MissionDecomposer()
        mission = {"id": "m3", "name": "Battery Mission", "status": "planning"}
        teams = [
            _make_team("t1", 0, 0, 20, 20, role="relay"),
        ]
        objectives = [
            _make_objective("o1", 5, 5, 7, 7),
        ]
        constraints = [
            _make_constraint("c1", "battery_reserve", {"min_pct": 50}),
        ]
        assets = [
            _make_asset("a1", (5, 5), 90),
            _make_asset("a2", (6, 6), 80),
            _make_asset("a3", (7, 7), 70),
            _make_asset("a4", (8, 8), 60),
        ]

        plan = decomposer.decompose(mission, teams, objectives, constraints, assets)

        total_assigned = sum(len(ta.asset_ids) for ta in plan.team_assignments)
        assert total_assigned == 2


class TestValidate:
    def test_valid_plan(self):
        decomposer = MissionDecomposer()
        plan = MissionPlan(
            mission_id="m1",
            team_assignments=[
                TeamAssignment(
                    team_id="t1",
                    sector=(0, 0, 10, 10),
                    objective_ids=["o1", "o2"],
                    asset_ids=["a1", "a2", "a3"],
                ),
            ],
            unassigned_objectives=[],
        )
        assets = [
            _make_asset("a1", (5, 5)),
            _make_asset("a2", (6, 6)),
            _make_asset("a3", (7, 7)),
        ]
        constraints: list[dict] = []

        result = decomposer.validate(plan, assets, constraints)

        assert result.valid is True
        assert len(result.violations) == 0

    def test_validate_catches_no_fly_violation(self):
        decomposer = MissionDecomposer()
        plan = MissionPlan(
            mission_id="m1",
            team_assignments=[
                TeamAssignment(
                    team_id="t1",
                    sector=(8, 8, 12, 12),
                    objective_ids=["o1"],
                    asset_ids=["a1"],
                ),
            ],
            unassigned_objectives=[],
        )
        assets = [_make_asset("a1", (10, 10))]
        constraints = [
            _make_constraint("c1", "no_fly", {"center_x": 10.0, "center_y": 10.0, "radius": 2.0}),
        ]

        result = decomposer.validate(plan, assets, constraints)

        assert result.valid is False
        assert len(result.violations) > 0
        assert any("no-fly" in v for v in result.violations)
