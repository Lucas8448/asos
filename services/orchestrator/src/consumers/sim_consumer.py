from __future__ import annotations

import json

from aiokafka import AIOKafkaConsumer

from src.config import settings


class SimConsumer:
    def __init__(self) -> None:
        self._snapshots: dict[str, dict] = {}
        self._consumer: AIOKafkaConsumer | None = None
        self._running = False

    async def start(self) -> None:
        self._consumer = AIOKafkaConsumer(
            "telemetry",
            bootstrap_servers=settings.redpanda_brokers,
            group_id="orchestrator",
            auto_offset_reset="latest",
            value_deserializer=lambda v: json.loads(v),
        )
        await self._consumer.start()
        self._running = True
        import asyncio
        asyncio.get_event_loop().create_task(self._consume_loop())

    async def _consume_loop(self) -> None:
        assert self._consumer is not None
        try:
            async for msg in self._consumer:
                data = msg.value
                asset_id = data.get("asset_id")
                if asset_id:
                    self._snapshots[asset_id] = data
        except Exception:
            self._running = False

    async def stop(self) -> None:
        self._running = False
        if self._consumer:
            await self._consumer.stop()

    def get_snapshots(self) -> list[dict]:
        return list(self._snapshots.values())
