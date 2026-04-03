from dataclasses import dataclass
import random
import math


TERRAIN_DEFAULTS: dict[str, tuple[float, float]] = {
    "open": (1.0, 1.0),
    "obstacle": (5.0, 0.0),
    "road": (0.8, 1.0),
    "building": (3.0, 0.5),
}


@dataclass
class TerrainCell:
    cell_type: str
    movement_cost: float
    visibility_modifier: float


class Theater:
    def __init__(self, seed: int = 42, width: int = 100, height: int = 100) -> None:
        self.seed = seed
        self.width = width
        self.height = height
        self.grid: list[list[TerrainCell]] = self._generate(seed)

    def _generate(self, seed: int) -> list[list[TerrainCell]]:
        rng = random.Random(seed)
        grid: list[list[TerrainCell]] = []
        for _ in range(self.height):
            row: list[TerrainCell] = []
            for _ in range(self.width):
                roll = rng.random()
                if roll < 0.10:
                    ct = "obstacle"
                elif roll < 0.15:
                    ct = "road"
                elif roll < 0.18:
                    ct = "building"
                else:
                    ct = "open"
                mc, vm = TERRAIN_DEFAULTS[ct]
                row.append(TerrainCell(cell_type=ct, movement_cost=mc, visibility_modifier=vm))
            grid.append(row)
        return grid

    def get_cell(self, x: int, y: int) -> TerrainCell:
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            raise IndexError(f"Cell ({x}, {y}) out of bounds for {self.width}x{self.height} theater")
        return self.grid[y][x]

    def line_of_sight(
        self, from_pos: tuple[int, int], to_pos: tuple[int, int]
    ) -> tuple[bool, float]:
        cells = self._bresenham(from_pos[0], from_pos[1], to_pos[0], to_pos[1])
        quality = 1.0
        for cx, cy in cells:
            cell = self.get_cell(cx, cy)
            if cell.cell_type == "obstacle":
                return (False, 0.0)
            quality *= cell.visibility_modifier
        quality = max(0.0, min(1.0, quality))
        return (True, quality)

    @staticmethod
    def _bresenham(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
        points: list[tuple[int, int]] = []
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            points.append((x0, y0))
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy
        return points

    def serialize(self) -> dict:
        cells = [
            [self.grid[y][x].cell_type for x in range(self.width)]
            for y in range(self.height)
        ]
        return {
            "width": self.width,
            "height": self.height,
            "seed": self.seed,
            "cells": cells,
        }

    def get_valid_positions(self, n: int, seed: int = 42) -> list[tuple[int, int]]:
        valid = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if self.grid[y][x].cell_type != "obstacle"
        ]
        if n > len(valid):
            raise ValueError(
                f"Requested {n} positions but only {len(valid)} non-obstacle cells available"
            )
        rng = random.Random(seed)
        return rng.sample(valid, n)
