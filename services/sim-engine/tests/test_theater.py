import pytest
from src.engine.theater import Theater, TerrainCell
from src.engine.world import WorldState


class TestTheaterDeterminism:
    def test_same_seed_produces_identical_grids(self):
        a = Theater(seed=42).serialize()
        b = Theater(seed=42).serialize()
        assert a == b

    def test_different_seeds_produce_different_grids(self):
        a = Theater(seed=42).serialize()
        b = Theater(seed=99).serialize()
        assert a != b


class TestGetCell:
    def test_returns_terrain_cell(self):
        t = Theater(seed=42)
        cell = t.get_cell(0, 0)
        assert isinstance(cell, TerrainCell)
        assert cell.cell_type in ("open", "obstacle", "road", "building")

    def test_out_of_bounds_raises(self):
        t = Theater(seed=42)
        with pytest.raises(IndexError):
            t.get_cell(100, 0)
        with pytest.raises(IndexError):
            t.get_cell(-1, 0)
        with pytest.raises(IndexError):
            t.get_cell(0, 100)


class TestLineOfSight:
    def test_returns_tuple(self):
        t = Theater(seed=42)
        result = t.line_of_sight((0, 0), (10, 10))
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], bool)
        assert isinstance(result[1], float)

    def test_same_cell_always_visible(self):
        t = Theater(seed=42)
        unobstructed, quality = t.line_of_sight((50, 50), (50, 50))
        cell = t.get_cell(50, 50)
        if cell.cell_type == "obstacle":
            assert not unobstructed
        else:
            assert unobstructed
            assert quality > 0.0

    def test_quality_in_range(self):
        t = Theater(seed=42)
        _, quality = t.line_of_sight((0, 0), (20, 20))
        assert 0.0 <= quality <= 1.0


class TestGetValidPositions:
    def test_returns_exact_count(self):
        t = Theater(seed=42)
        positions = t.get_valid_positions(30, seed=42)
        assert len(positions) == 30

    def test_positions_are_unique(self):
        t = Theater(seed=42)
        positions = t.get_valid_positions(30, seed=42)
        assert len(set(positions)) == 30

    def test_no_obstacles_in_positions(self):
        t = Theater(seed=42)
        positions = t.get_valid_positions(30, seed=42)
        for x, y in positions:
            assert t.get_cell(x, y).cell_type != "obstacle"

    def test_raises_if_too_many_requested(self):
        t = Theater(seed=42, width=3, height=3)
        total_non_obstacle = sum(
            1 for y in range(3) for x in range(3) if t.get_cell(x, y).cell_type != "obstacle"
        )
        with pytest.raises(ValueError):
            t.get_valid_positions(total_non_obstacle + 1)


class TestWorldState:
    def test_to_dict_roundtrip(self):
        ws = WorldState(
            tick=5,
            mission_id="m-001",
            asset_positions={"a1": (10.0, 20.0)},
            asset_states={"a1": "moving"},
            contact_positions={"c1": (30.0, 40.0)},
            active_threat_zones=[{"center": [50, 50], "radius": 10}],
        )
        d = ws.to_dict()
        assert d["tick"] == 5
        assert d["mission_id"] == "m-001"
        assert d["asset_positions"]["a1"] == [10.0, 20.0]
        assert d["asset_states"]["a1"] == "moving"
        assert d["contact_positions"]["c1"] == [30.0, 40.0]
        assert len(d["active_threat_zones"]) == 1

    def test_defaults(self):
        ws = WorldState()
        d = ws.to_dict()
        assert d["tick"] == 0
        assert d["mission_id"] == ""
        assert d["asset_positions"] == {}
        assert d["asset_states"] == {}
        assert d["contact_positions"] == {}
        assert d["active_threat_zones"] == []
