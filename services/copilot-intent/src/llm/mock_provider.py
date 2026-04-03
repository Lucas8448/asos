from .provider import LLMProvider


class MockLLMProvider(LLMProvider):
    async def parse_intent(self, text: str, fleet_state: dict) -> dict:
        return {
            "objectives": [
                {"type": "search", "sector": "B2-D4"},
                {"type": "relay", "sector": "C3"},
            ],
            "constraints": [
                {"type": "battery_reserve", "value": 0.3},
            ],
            "confidence": 0.95,
        }

    async def generate_explanation(self, event: dict, context: dict) -> dict:
        return {
            "explanation_id": "mock-1",
            "entity_id": "",
            "what": "Mock action",
            "why": "Rule-based logic",
            "what_changed": "State updated",
            "what_next": "Continue monitoring",
            "confidence": 0.9,
        }

    async def answer_question(self, question: str, mission_state: dict) -> str:
        return "Mock answer: mission is ongoing"

    async def summarize_after_action(self, mission_log: dict) -> str:
        return "Mock summary: mission completed successfully"
