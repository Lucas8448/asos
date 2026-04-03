import asyncio
import json
import logging

from aiokafka import AIOKafkaConsumer

from src.config import settings
from src.api.ws import broadcast_explanation

logger = logging.getLogger(__name__)


class AlertSubscriber:
    def __init__(self, llm_provider):
        self.llm_provider = llm_provider
        self.consumer: AIOKafkaConsumer | None = None
        self.running = False

    async def start(self):
        self.consumer = AIOKafkaConsumer(
            "alerts",
            bootstrap_servers=settings.redpanda_brokers,
            group_id="copilot-intent-alerts",
            value_deserializer=lambda v: json.loads(v.decode("utf-8")),
            auto_offset_reset="latest",
        )
        try:
            await self.consumer.start()
            self.running = True
            logger.info("AlertSubscriber started")
        except Exception:
            logger.warning("AlertSubscriber failed to connect to Redpanda — running without alert subscription")
            self.consumer = None
            return

    async def run(self):
        if not self.consumer:
            return
        try:
            async for msg in self.consumer:
                try:
                    event = msg.value
                    if event.get("event_type") == "fallback_activated":
                        await self._handle_fallback(event)
                except Exception:
                    logger.exception("Error processing alert")
        except Exception:
            logger.exception("AlertSubscriber loop error")

    async def _handle_fallback(self, event: dict):
        from src.models import MissionContext

        ctx = MissionContext()
        explanation = await self.llm_provider.generate_explanation(event, ctx)
        await broadcast_explanation(explanation.model_dump())

    async def stop(self):
        self.running = False
        if self.consumer:
            await self.consumer.stop()
