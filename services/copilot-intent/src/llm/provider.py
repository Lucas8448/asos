from abc import ABC, abstractmethod
from src.models import MissionContext, StructuredIntent, Explanation


class LLMProvider(ABC):
    @abstractmethod
    async def parse_intent(self, text: str, context: MissionContext) -> StructuredIntent:
        ...

    @abstractmethod
    async def generate_explanation(self, event: dict, context: MissionContext) -> Explanation:
        ...
