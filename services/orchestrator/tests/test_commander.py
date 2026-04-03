import asyncio

import pytest

from src.commander import CommanderLoop


@pytest.fixture
def commander():
    return CommanderLoop(interval=0.05)


async def test_start_and_stop(commander: CommanderLoop):
    assert commander.running is False
    await commander.start()
    assert commander.running is True
    await commander.stop()
    assert commander.running is False


async def test_tick_increments(commander: CommanderLoop):
    await commander.start()
    await asyncio.sleep(0.15)
    assert commander.tick > 0
    await commander.stop()


async def test_get_status_shape(commander: CommanderLoop):
    await commander.start()
    await asyncio.sleep(0.1)
    status = commander.get_status()
    assert "running" in status
    assert "tick" in status
    assert "last_summary" in status
    assert "mission_complete" in status
    assert status["running"] is True
    assert status["tick"] > 0
    assert "tick" in status["last_summary"]
    assert "timestamp" in status["last_summary"]
    assert "mission_complete" in status["last_summary"]
    await commander.stop()


async def test_trigger_replan(commander: CommanderLoop):
    await commander.start()
    await asyncio.sleep(0.1)
    result = await commander.trigger_replan(team_id="alpha")
    assert result["replanned"] is True
    assert result["team_id"] == "alpha"
    assert result["tick"] == commander.tick
    await commander.stop()


async def test_trigger_replan_no_team(commander: CommanderLoop):
    result = await commander.trigger_replan()
    assert result["replanned"] is True
    assert result["team_id"] is None


async def test_start_idempotent(commander: CommanderLoop):
    await commander.start()
    task1 = commander._task
    await commander.start()
    task2 = commander._task
    assert task1 is task2
    await commander.stop()
