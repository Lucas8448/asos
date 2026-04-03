import pytest
from src.llm.mock_provider import MockLLMProvider


@pytest.fixture
def provider():
    return MockLLMProvider()


@pytest.mark.asyncio
async def test_parse_intent_returns_objectives(provider):
    result = await provider.parse_intent("search sector B2", {})
    assert isinstance(result, dict)
    assert "objectives" in result
    assert len(result["objectives"]) > 0


@pytest.mark.asyncio
async def test_generate_explanation_returns_what(provider):
    result = await provider.generate_explanation({}, {})
    assert isinstance(result, dict)
    assert "what" in result
