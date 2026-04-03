class AllocationError(Exception):
    pass


class GreedyAllocator:
    def allocate(
        self,
        teams: list[dict],
        assets: list[dict],
        objectives: list[dict],
    ) -> dict[str, list[str]]:
        if not assets:
            raise AllocationError("No assets available")

        sorted_assets = sorted(assets, key=lambda a: a["battery"], reverse=True)

        objective_count: dict[str, int] = {}
        for team in teams:
            sx, sy = team["sector"]["x1"], team["sector"]["y1"]
            ex, ey = team["sector"]["x2"], team["sector"]["y2"]
            count = 0
            for obj in objectives:
                ox, oy = obj["pos"]
                if sx <= ox <= ex and sy <= oy <= ey:
                    count += 1
            objective_count[team["id"]] = max(count, 1)

        allocation: dict[str, list[str]] = {t["id"]: [] for t in teams}

        relay_team_id = None
        for t in teams:
            if t["role"] == "relay":
                relay_team_id = t["id"]
                break
        if relay_team_id is None:
            relay_team_id = teams[0]["id"]

        relay_assets = [a for a in sorted_assets if a["asset_class"] == "relay"]
        normal_assets = [a for a in sorted_assets if a["asset_class"] != "relay"]

        for a in relay_assets:
            allocation[relay_team_id].append(a["id"])

        if len(teams) > 1:
            total_weight = sum(objective_count[t["id"]] for t in teams)
            team_ids = [t["id"] for t in teams]
            weights = [objective_count[tid] / total_weight for tid in team_ids]

            assigned = [0] * len(team_ids)
            for a in normal_assets:
                best_idx = 0
                best_deficit = -float("inf")
                for i, tid in enumerate(team_ids):
                    target = weights[i] * (sum(assigned) + 1)
                    deficit = target - assigned[i]
                    if deficit > best_deficit:
                        best_deficit = deficit
                        best_idx = i
                allocation[team_ids[best_idx]].append(a["id"])
                assigned[best_idx] += 1
        else:
            for a in normal_assets:
                allocation[teams[0]["id"]].append(a["id"])

        for tid in allocation:
            if not allocation[tid] and normal_assets:
                for other_tid in allocation:
                    if len(allocation[other_tid]) > 1:
                        stolen = allocation[other_tid].pop()
                        allocation[tid].append(stolen)
                        break

        return allocation

    def reallocate(
        self,
        current: dict[str, list[str]],
        lost_assets: list[str],
        available: list[str],
    ) -> dict[str, list[str]]:
        lost_set = set(lost_assets)
        updated: dict[str, list[str]] = {}
        for tid, asset_ids in current.items():
            updated[tid] = [a for a in asset_ids if a not in lost_set]

        for asset_id in available:
            min_team = min(updated, key=lambda t: len(updated[t]))
            updated[min_team].append(asset_id)

        return updated
