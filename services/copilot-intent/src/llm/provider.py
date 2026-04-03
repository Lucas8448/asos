from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    async def parse_intent(self, text: str, fleet_state: dict) -> dict:
        ...

    @abstractmethod
    async def generate_explanation(self, event: dict, context: dict) -> dict:
        ...

    @abstractmethod
    async def answer_question(self, question: str, mission_state: dict) -> str:
        ...

    @abstractmethod
    async def summarize_after_action(self, mission_log: dict) -> str:
        ...
