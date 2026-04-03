import pytest

from src.planning.allocator import AllocationError, GreedyAllocator


def _make_team(tid: str, role: str = "recon", sector: dict | None = None) -> dict:
    return {
        "id": tid,
        "role": role,
        "sector": sector or {"x1": 0, "y1": 0, "x2": 100, "y2": 100},
    }


def _make_asset(aid: str, battery: float = 100.0, asset_class: str = "uav") -> dict:
    return {
        "id": aid,
        "pos": (50.0, 50.0),
        "asset_class": asset_class,
        "battery": battery,
        "state": "idle",
        "comms_quality": 1.0,
    }


def _make_objective(oid: str, pos: tuple = (50.0, 50.0)) -> dict:
    return {"id": oid, "pos": pos}


class TestAllocate:
    def test_30_assets_to_3_teams(self):
        allocator = GreedyAllocator()
        teams = [_make_team(f"t{i}") for i in range(3)]
        assets = [_make_asset(f"a{i}", battery=100.0 - i) for i in range(30)]
        objectives = [_make_objective(f"o{i}") for i in range(6)]

        result = allocator.allocate(teams, assets, objectives)

        all_assigned = []
        for tid in result:
            all_assigned.extend(result[tid])
        assert len(all_assigned) == 30
        assert set(all_assigned) == {f"a{i}" for i in range(30)}
        for tid in result:
            assert len(result[tid]) >= 1

    def test_empty_assets_raises_allocation_error(self):
        allocator = GreedyAllocator()
        teams = [_make_team("t0")]
        with pytest.raises(AllocationError, match="No assets available"):
            allocator.allocate(teams, [], [])

    def test_relay_assets_go_to_relay_team(self):
        allocator = GreedyAllocator()
        teams = [
            _make_team("recon1", role="recon"),
            _make_team("relay1", role="relay"),
            _make_team("recon2", role="recon"),
        ]
        assets = [
            _make_asset("r1", battery=90, asset_class="relay"),
            _make_asset("r2", battery=80, asset_class="relay"),
            _make_asset("u1", battery=100, asset_class="uav"),
            _make_asset("u2", battery=95, asset_class="uav"),
            _make_asset("u3", battery=85, asset_class="uav"),
            _make_asset("u4", battery=75, asset_class="uav"),
        ]
        objectives = [_make_objective("o1")]

        result = allocator.allocate(teams, assets, objectives)

        assert "r1" in result["relay1"]
        assert "r2" in result["relay1"]

    def test_single_team_gets_all_assets(self):
        allocator = GreedyAllocator()
        teams = [_make_team("solo")]
        assets = [_make_asset(f"a{i}", battery=100.0 - i) for i in range(10)]
        objectives = [_make_objective("o1")]

        result = allocator.allocate(teams, assets, objectives)

        assert len(result["solo"]) == 10

    def test_reallocate_removes_lost_and_redistributes(self):
        allocator = GreedyAllocator()
        current = {
            "t0": ["a0", "a1", "a2"],
            "t1": ["a3", "a4"],
            "t2": ["a5"],
        }
        lost = ["a2", "a4"]
        available = ["a6", "a7"]

        result = allocator.reallocate(current, lost, available)

        all_assets = []
        for tid in result:
            all_assets.extend(result[tid])
        assert "a2" not in all_assets
        assert "a4" not in all_assets
        assert "a6" in all_assets
        assert "a7" in all_assets
        assert len(result["t0"]) == 2
        assert len(all_assets) == 6
