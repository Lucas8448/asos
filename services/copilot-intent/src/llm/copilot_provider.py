import json
import logging
from src.llm.provider import LLMProvider
from src.llm.mock_provider import MockLLMProvider
from src.models import MissionContext, StructuredIntent, Explanation, ObjectiveSpec, ConstraintSpec

logger = logging.getLogger(__name__)


class CopilotLLMProvider(LLMProvider):
    def __init__(self):
        self._fallback = MockLLMProvider()
        self._client = None
        try:
            from copilot_sdk import CopilotClient
            self._client = CopilotClient()
        except Exception as e:
            logger.warning(f"Copilot SDK unavailable, will use fallback: {e}")

    async def parse_intent(self, text: str, context: MissionContext) -> StructuredIntent:
        if not self._client:
            return await self._fallback.parse_intent(text, context)

        try:
            system_msg = (
                "You are a mission planning assistant for a simulation sandbox. "
                "Given operator intent text, return a JSON object with fields: "
                "objectives (list of {type, sector, priority}), "
                "constraints (list of {type, value, min_reserve}), "
                "priority (string: low/medium/high), "
                "confidence (float 0-1). "
                "Respond with valid JSON only."
            )
            user_msg = f"Mission context: {context.model_dump_json()}\n\nOperator intent: {text}"

            response = await self._client.complete(messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg},
            ])

            response_text = response.choices[0].message.content
            data = json.loads(response_text)
            return StructuredIntent(
                objectives=[ObjectiveSpec(**o) for o in data.get("objectives", [])],
                constraints=[ConstraintSpec(**c) for c in data.get("constraints", [])],
                priority=data.get("priority", "medium"),
                confidence=data.get("confidence", 0.5),
            )
        except Exception as e:
            logger.warning(f"Copilot SDK parse_intent failed, falling back to mock: {e}")
            return await self._fallback.parse_intent(text, context)

    async def generate_explanation(self, event: dict, context: MissionContext) -> Explanation:
        if not self._client:
            return await self._fallback.generate_explanation(event, context)

        try:
            prompt = (
                f"Explain this simulation event in plain language for an operator: "
                f"{json.dumps(event)}. Context: {context.model_dump_json()}. "
                f"Return JSON: {{text, decision_rationale, alternatives_considered}}"
            )

            response = await self._client.complete(messages=[
                {"role": "system", "content": "You are a mission explainability assistant. Respond with valid JSON only."},
                {"role": "user", "content": prompt},
            ])

            response_text = response.choices[0].message.content
            data = json.loads(response_text)
            return Explanation(
                event_id=event.get("id", event.get("event_id", "")),
                entity_id=event.get("entity_id", ""),
                text=data.get("text", ""),
                decision_rationale=data.get("decision_rationale", ""),
                alternatives_considered=data.get("alternatives_considered", []),
            )
        except Exception as e:
            logger.warning(f"Copilot SDK generate_explanation failed, falling back to mock: {e}")
            return await self._fallback.generate_explanation(event, context)
