from __future__ import annotations

import math


class TeamLeader:
    def __init__(
        self,
        team_id: str,
        sector: tuple[float, float, float, float],
        role: str,
        assigned_assets: list[str] | None = None,
    ):
        self.team_id = team_id
        self.sector = sector
        self.role = role
        self.assigned_assets: list[str] = assigned_assets or []
        self.objectives: list[dict] = []
        self._visited_cells: set[tuple[int, int]] = set()

    def _sector_grid_cells(self) -> list[tuple[int, int]]:
        x1, y1, x2, y2 = self.sector
        cells: list[tuple[int, int]] = []
        x = x1
        while x <= x2:
            y = y1
            while y <= y2:
                cells.append((int(x), int(y)))
                y += 5
            x += 5
        return cells

    def _nearest_unvisited(self, pos: tuple[float, float]) -> tuple[int, int] | None:
        cells = self._sector_grid_cells()
        unvisited = [c for c in cells if c not in self._visited_cells]
        if not unvisited:
            return None
        return min(unvisited, key=lambda c: math.hypot(c[0] - pos[0], c[1] - pos[1]))

    def receive_assignment(self, asset_ids: list[str], objectives: list[dict]) -> None:
        self.objectives = objectives
        self.assigned_assets = asset_ids

    def tick(self, asset_snapshots: list[dict]) -> list[dict]:
        snapshot_map: dict[str, dict] = {s["id"]: s for s in asset_snapshots}
        commands: list[dict] = []

        for asset_id in self.assigned_assets:
            snap = snapshot_map.get(asset_id)
            if snap is None:
                continue
            if snap["state"] == "lost_link":
                continue
            if snap["battery"] < 0.25:
                commands.append({"type": "return_to_base", "asset_id": asset_id})
                continue
            target = self._nearest_unvisited(snap["pos"])
            if target is not None:
                self._visited_cells.add(target)
                commands.append({"type": "waypoint", "asset_id": asset_id, "target": target})

        return commands

    def handle_asset_lost(self, asset_id: str) -> None:
        if asset_id in self.assigned_assets:
            self.assigned_assets.remove(asset_id)
