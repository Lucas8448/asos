from dataclasses import dataclass, field
import math


@dataclass
class ConstraintResult:
    satisfied: bool
    reserve_count: int = 0
    required: int = 0


@dataclass
class ZoneViolation:
    team_id: str
    asset_id: str
    zone_id: str
    pos: tuple[float, float]


@dataclass
class ExclusionZone:
    id: str
    center_x: float
    center_y: float
    radius: float


class FleetConstraintEnforcer:
    def check_reserve(
        self,
        allocation: dict[str, list[str]],
        total_assets: int,
        min_reserve_pct: float,
    ) -> ConstraintResult:
        total_assigned = sum(len(v) for v in allocation.values())
        reserve_count = total_assets - total_assigned
        required = math.ceil(total_assets * min_reserve_pct)
        return ConstraintResult(
            satisfied=reserve_count >= required,
            reserve_count=reserve_count,
            required=required,
        )

    def check_zone_violations(
        self,
        assignments: list[dict],
        zones: list[dict],
    ) -> list[ZoneViolation]:
        violations: list[ZoneViolation] = []
        for a in assignments:
            ax, ay = a["pos"]
            for z in zones:
                dx = ax - z["center_x"]
                dy = ay - z["center_y"]
                dist = math.sqrt(dx * dx + dy * dy)
                if dist <= z["radius"]:
                    violations.append(
                        ZoneViolation(
                            team_id=a["team_id"],
                            asset_id=a["asset_id"],
                            zone_id=z["id"],
                            pos=a["pos"],
                        )
                    )
        return violations

    def check_relay_coverage(
        self,
        teams: list[dict],
        allocation: dict[str, list[str]],
        asset_positions: dict[str, tuple[float, float]],
        base_pos: tuple[float, float] = (50.0, 50.0),
    ) -> list[str]:
        missing: list[str] = []
        for team in teams:
            if team["role"] == "relay":
                continue
            team_id = team["id"]
            assigned = allocation.get(team_id, [])
            has_close_relay = False
            for asset_id in assigned:
                if "relay" not in asset_id:
                    continue
                pos = asset_positions.get(asset_id)
                if pos is None:
                    continue
                dx = pos[0] - base_pos[0]
                dy = pos[1] - base_pos[1]
                dist = math.sqrt(dx * dx + dy * dy)
                if dist <= 30.0:
                    has_close_relay = True
                    break
            if not has_close_relay:
                missing.append(team_id)
        return missing
