import re
from src.llm.provider import LLMProvider
from src.models import MissionContext, StructuredIntent, Explanation, ObjectiveSpec, ConstraintSpec


class MockLLMProvider(LLMProvider):
    async def parse_intent(self, text: str, context: MissionContext) -> StructuredIntent:
        objectives: list[ObjectiveSpec] = []
        constraints: list[ConstraintSpec] = []
        lower = text.lower()

        if "search" in lower:
            sector = None
            sector_match = re.search(r"sector\s+([A-Za-z0-9\-]+)", text, re.IGNORECASE)
            if sector_match:
                sector = sector_match.group(1)
            objectives.append(ObjectiveSpec(type="search", sector=sector, priority=1))

        if "relay" in lower:
            objectives.append(ObjectiveSpec(type="relay", priority=2))

        if "observe" in lower or "monitor" in lower:
            objectives.append(ObjectiveSpec(type="observe", priority=2))

        reserve_match = re.search(r"(?:reserve|keep)\s+(\d+)\s*%", text, re.IGNORECASE)
        if reserve_match:
            pct = int(reserve_match.group(1))
            constraints.append(ConstraintSpec(type="battery_reserve", min_reserve=pct / 100.0, value=pct / 100.0))

        if not objectives:
            objectives.append(ObjectiveSpec(type="search", priority=1))

        return StructuredIntent(
            objectives=objectives,
            constraints=constraints,
            priority="medium",
            confidence=0.95,
        )

    async def generate_explanation(self, event: dict, context: MissionContext) -> Explanation:
        event_type = event.get("type", event.get("event_type", "unknown"))
        trigger = event.get("trigger", "system")
        return Explanation(
            event_id=event.get("id", event.get("event_id", "")),
            entity_id=event.get("entity_id", ""),
            text=f"Decision: {event_type} — Rationale: rule-based {event_type} logic triggered by {trigger}",
            decision_rationale=f"Rule-based {event_type} logic triggered by {trigger}",
            alternatives_considered=["No alternatives evaluated (mock provider)"],
        )
