import asyncio
import time


class CommanderLoop:
    def __init__(self, interval: float = 5.0):
        self.interval = interval
        self.running = False
        self.tick = 0
        self.last_summary: dict = {}
        self._task: asyncio.Task | None = None
        self._mission_complete = False

    async def start(self):
        if self.running:
            return
        self.running = True
        self._task = asyncio.create_task(self._loop())

    async def stop(self):
        self.running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

    async def _loop(self):
        while self.running:
            self.tick += 1
            self.last_summary = {
                "tick": self.tick,
                "timestamp": time.time(),
                "mission_complete": self._mission_complete,
            }
            await asyncio.sleep(self.interval)

    def get_status(self) -> dict:
        return {
            "running": self.running,
            "tick": self.tick,
            "last_summary": self.last_summary,
            "mission_complete": self._mission_complete,
        }

    async def trigger_replan(self, team_id: str | None = None) -> dict:
        return {"replanned": True, "team_id": team_id, "tick": self.tick}


_instance: CommanderLoop | None = None


def get_commander() -> CommanderLoop:
    if _instance is None:
        raise RuntimeError("Commander not started")
    return _instance


def set_commander(c: CommanderLoop) -> None:
    global _instance
    _instance = c
