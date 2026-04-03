import asyncio
import json
import logging
import random
import time

from aiokafka import AIOKafkaProducer
from sqlalchemy import select

import src.db as _db
from src.config import settings
from src.models.asset import Asset

logger = logging.getLogger(__name__)


class SimLoop:
    def __init__(self):
        self.running = False
        self.tick = 0
        self.producer: AIOKafkaProducer | None = None
        self.asset_positions: dict[str, tuple[float, float]] = {}
        self.asset_states: dict[str, str] = {}

    async def start(self):
        self.producer = AIOKafkaProducer(bootstrap_servers=settings.redpanda_brokers)
        await self.producer.start()
        self.running = True

        rng = random.Random(settings.sim_seed)

        async with _db.async_session() as session:
            result = await session.execute(select(Asset))
            assets = result.scalars().all()
            for asset in assets:
                self.asset_positions[asset.id] = (
                    rng.uniform(0.0, 100.0),
                    rng.uniform(0.0, 100.0),
                )
                self.asset_states[asset.id] = "idle"

        logger.info("SimLoop started")

    async def stop(self):
        self.running = False
        if self.producer:
            await self.producer.stop()
        logger.info("SimLoop stopped")

    async def run(self):
        while self.running:
            self.tick += 1
            for asset_id, (x, y) in self.asset_positions.items():
                event = {
                    "event_type": "asset_telemetry",
                    "asset_id": asset_id,
                    "timestamp": time.time(),
                    "position": {"x": x, "y": y},
                    "battery": 1.0,
                    "comms_quality": 1.0,
                    "state": self.asset_states.get(asset_id, "idle"),
                    "heading": 0.0,
                    "speed": 0.0,
                    "sensor_contacts": [],
                }
                try:
                    await self.producer.send_and_wait(
                        "telemetry",
                        key=asset_id.encode("utf-8"),
                        value=json.dumps(event).encode("utf-8"),
                    )
                except Exception:
                    logger.exception("Failed to produce telemetry for asset %s", asset_id)
            await asyncio.sleep(1.0 / settings.sim_tick_hz)

    async def get_status(self) -> dict:
        return {
            "tick": self.tick,
            "running": self.running,
            "asset_count": len(self.asset_positions),
            "seed": settings.sim_seed,
        }
