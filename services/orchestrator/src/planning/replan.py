from dataclasses import dataclass


PRIORITY_RANK = {"high": 3, "medium": 2, "low": 1}


@dataclass
class ReplanDecision:
    should_replan: bool
    reason: str
    priority: str


class ReplanTrigger:
    def __init__(self) -> None:
        self._lost_link_history: dict[str, list[int]] = {}

    def check(
        self,
        team_id: str,
        events: list[dict],
        asset_snapshots: list[dict],
        current_tick: int = 0,
    ) -> ReplanDecision:
        candidates: list[ReplanDecision] = []

        if asset_snapshots:
            avg_battery = sum(s["battery"] for s in asset_snapshots) / len(asset_snapshots)
            if avg_battery < 0.3:
                candidates.append(ReplanDecision(should_replan=True, reason="Team battery critical", priority="high"))

        lost_link_count = sum(1 for s in asset_snapshots if s["state"] == "lost_link")
        if lost_link_count >= 2:
            candidates.append(
                ReplanDecision(should_replan=True, reason="Multiple assets lost link", priority="medium")
            )

        if asset_snapshots and all(s["state"] in ("execute", "idle") for s in asset_snapshots):
            candidates.append(
                ReplanDecision(should_replan=True, reason="Objectives coverage complete", priority="low")
            )

        if not candidates:
            return ReplanDecision(should_replan=False, reason="", priority="low")

        return max(candidates, key=lambda d: PRIORITY_RANK[d.priority])
