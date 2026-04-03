from src.agents.team_leader import TeamLeader


def _snap(asset_id, pos=(10.0, 10.0), state="idle", battery=0.80, comms_quality=1.0):
    return {
        "id": asset_id,
        "pos": pos,
        "state": state,
        "battery": battery,
        "comms_quality": comms_quality,
    }


class TestWaypointCommands:
    def test_three_idle_assets_get_waypoint_commands(self):
        leader = TeamLeader(
            team_id="alpha",
            sector=(0, 0, 20, 20),
            role="search",
            assigned_assets=["a1", "a2", "a3"],
        )
        snapshots = [
            _snap("a1", pos=(0.0, 0.0)),
            _snap("a2", pos=(5.0, 5.0)),
            _snap("a3", pos=(10.0, 10.0)),
        ]
        cmds = leader.tick(snapshots)
        assert len(cmds) == 3
        for cmd in cmds:
            assert cmd["type"] == "waypoint"
            assert "target" in cmd


class TestLowBattery:
    def test_low_battery_returns_to_base(self):
        leader = TeamLeader(
            team_id="bravo",
            sector=(0, 0, 50, 50),
            role="search",
            assigned_assets=["b1"],
        )
        snapshots = [_snap("b1", battery=0.20)]
        cmds = leader.tick(snapshots)
        assert len(cmds) == 1
        assert cmds[0]["type"] == "return_to_base"
        assert cmds[0]["asset_id"] == "b1"


class TestLostLink:
    def test_lost_link_asset_skipped(self):
        leader = TeamLeader(
            team_id="charlie",
            sector=(0, 0, 50, 50),
            role="observe",
            assigned_assets=["c1", "c2"],
        )
        snapshots = [
            _snap("c1", state="lost_link"),
            _snap("c2", state="idle"),
        ]
        cmds = leader.tick(snapshots)
        assert len(cmds) == 1
        assert cmds[0]["asset_id"] == "c2"


class TestHandleAssetLost:
    def test_removes_asset_from_assigned(self):
        leader = TeamLeader(
            team_id="delta",
            sector=(0, 0, 20, 20),
            role="relay",
            assigned_assets=["d1", "d2", "d3"],
        )
        leader.handle_asset_lost("d2")
        assert "d2" not in leader.assigned_assets
        assert len(leader.assigned_assets) == 2


class TestVisitedCellsTracked:
    def test_second_tick_targets_different_cells(self):
        leader = TeamLeader(
            team_id="echo",
            sector=(0, 0, 20, 20),
            role="search",
            assigned_assets=["e1"],
        )
        snap = [_snap("e1", pos=(0.0, 0.0))]
        cmds1 = leader.tick(snap)
        assert len(cmds1) == 1
        target1 = cmds1[0]["target"]

        cmds2 = leader.tick(snap)
        assert len(cmds2) == 1
        target2 = cmds2[0]["target"]

        assert target1 != target2
        assert len(leader._visited_cells) == 2
