import math
from dataclasses import dataclass, field

from src.planning.allocator import GreedyAllocator


@dataclass
class TeamAssignment:
    team_id: str
    sector: tuple[float, float, float, float]
    objective_ids: list[str]
    asset_ids: list[str]


@dataclass
class MissionPlan:
    mission_id: str
    team_assignments: list[TeamAssignment]
    unassigned_objectives: list[str] = field(default_factory=list)


@dataclass
class ValidationResult:
    valid: bool
    violations: list[str] = field(default_factory=list)


class MissionDecomposer:
    def __init__(self) -> None:
        self._allocator = GreedyAllocator()

    def _centroid(self, region: dict) -> tuple[float, float]:
        return ((region["x1"] + region["x2"]) / 2, (region["y1"] + region["y2"]) / 2)

    def _distance(self, a: tuple[float, float], b: tuple[float, float]) -> float:
        return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)

    def _in_no_fly(self, point: tuple[float, float], params: dict) -> bool:
        dx = point[0] - params["center_x"]
        dy = point[1] - params["center_y"]
        return math.sqrt(dx * dx + dy * dy) <= params["radius"]

    def decompose(
        self,
        mission: dict,
        teams: list[dict],
        objectives: list[dict],
        constraints: list[dict],
        assets: list[dict],
    ) -> MissionPlan:
        no_fly_zones = [c for c in constraints if c["type"] == "no_fly"]
        battery_constraints = [c for c in constraints if c["type"] == "battery_reserve"]

        team_centroids = {t["id"]: self._centroid(t["sector"]) for t in teams}

        team_objectives: dict[str, list[str]] = {t["id"]: [] for t in teams}
        unassigned: list[str] = []

        for obj in objectives:
            obj_centroid = self._centroid(obj["region"])

            in_no_fly = any(self._in_no_fly(obj_centroid, nfz["params"]) for nfz in no_fly_zones)
            if in_no_fly:
                unassigned.append(obj["id"])
                continue

            best_team = min(team_centroids, key=lambda tid: self._distance(obj_centroid, team_centroids[tid]))
            team_objectives[best_team].append(obj["id"])

        available_assets = list(assets)
        for bc in battery_constraints:
            min_pct = bc["params"]["min_pct"]
            reserve_count = int(len(available_assets) * min_pct / 100)
            available_assets = sorted(available_assets, key=lambda a: a["battery"], reverse=True)
            available_assets = available_assets[:len(available_assets) - reserve_count]

        allocator_objectives = []
        for obj in objectives:
            if obj["id"] not in unassigned:
                obj_centroid = self._centroid(obj["region"])
                allocator_objectives.append({"id": obj["id"], "pos": obj_centroid})

        allocator_teams = []
        for t in teams:
            allocator_teams.append({"id": t["id"], "role": t["role"], "sector": t["sector"]})

        if available_assets and allocator_teams:
            allocation = self._allocator.allocate(allocator_teams, available_assets, allocator_objectives)
        else:
            allocation = {t["id"]: [] for t in teams}

        assignments = []
        for t in teams:
            s = t["sector"]
            assignments.append(
                TeamAssignment(
                    team_id=t["id"],
                    sector=(s["x1"], s["y1"], s["x2"], s["y2"]),
                    objective_ids=team_objectives[t["id"]],
                    asset_ids=allocation.get(t["id"], []),
                )
            )

        return MissionPlan(
            mission_id=mission["id"],
            team_assignments=assignments,
            unassigned_objectives=unassigned,
        )

    def validate(
        self,
        plan: MissionPlan,
        assets: list[dict],
        constraints: list[dict],
    ) -> ValidationResult:
        violations: list[str] = []

        total_assigned = sum(len(ta.asset_ids) for ta in plan.team_assignments)
        total_objectives = sum(len(ta.objective_ids) for ta in plan.team_assignments)
        if total_assigned < total_objectives:
            violations.append(
                f"Insufficient assets: {total_assigned} assigned but {total_objectives} objectives require coverage"
            )

        no_fly_zones = [c for c in constraints if c["type"] == "no_fly"]
        for ta in plan.team_assignments:
            for obj_id in ta.objective_ids:
                sx, sy, ex, ey = ta.sector
                obj_centroid = ((sx + ex) / 2, (sy + ey) / 2)
                for nfz in no_fly_zones:
                    if self._in_no_fly(obj_centroid, nfz["params"]):
                        violations.append(f"Objective {obj_id} in team {ta.team_id} is inside no-fly zone")

        return ValidationResult(valid=len(violations) == 0, violations=violations)
