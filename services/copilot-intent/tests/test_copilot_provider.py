import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from src.models import MissionContext, StructuredIntent, Explanation
import json


@pytest.fixture
def ctx():
    return MissionContext(mission_id="m1", active_teams=["t1"], asset_count=30, current_tick=0, active_constraints=[])


@pytest.fixture
def mock_copilot_response():
    choice = MagicMock()
    choice.message.content = json.dumps({
        "objectives": [{"type": "search", "sector": "B2", "priority": 1}],
        "constraints": [{"type": "battery_reserve", "value": 0.3, "min_reserve": 0.3}],
        "priority": "high",
        "confidence": 0.87,
    })
    response = MagicMock()
    response.choices = [choice]
    return response


@pytest.fixture
def mock_explanation_response():
    choice = MagicMock()
    choice.message.content = json.dumps({
        "text": "Asset rerouted due to low battery",
        "decision_rationale": "Battery below threshold triggered return-to-base",
        "alternatives_considered": ["Continue mission", "Reduce speed"],
    })
    response = MagicMock()
    response.choices = [choice]
    return response


@pytest.mark.asyncio
async def test_copilot_provider_parse_intent_with_mock_sdk(ctx, mock_copilot_response):
    mock_client = MagicMock()
    mock_client.complete = AsyncMock(return_value=mock_copilot_response)

    with patch.dict("sys.modules", {"copilot_sdk": MagicMock(CopilotClient=lambda: mock_client)}):
        from src.llm.copilot_provider import CopilotLLMProvider
        provider = CopilotLLMProvider()
        provider._client = mock_client

    result = await provider.parse_intent("Search sector B2", ctx)
    assert isinstance(result, StructuredIntent)
    assert result.confidence == 0.87
    assert any(o.type == "search" for o in result.objectives)


@pytest.mark.asyncio
async def test_copilot_provider_fallback_on_sdk_error(ctx):
    from src.llm.copilot_provider import CopilotLLMProvider
    provider = CopilotLLMProvider()
    provider._client = MagicMock()
    provider._client.complete = AsyncMock(side_effect=Exception("SDK error"))

    result = await provider.parse_intent("Search sector B2", ctx)
    assert isinstance(result, StructuredIntent)
    assert result.confidence == 0.95


@pytest.mark.asyncio
async def test_copilot_provider_fallback_when_no_client(ctx):
    from src.llm.copilot_provider import CopilotLLMProvider
    provider = CopilotLLMProvider()
    provider._client = None

    result = await provider.parse_intent("Search sector B2", ctx)
    assert isinstance(result, StructuredIntent)
    assert result.confidence == 0.95


@pytest.mark.asyncio
async def test_copilot_provider_generate_explanation(ctx, mock_explanation_response):
    mock_client = MagicMock()
    mock_client.complete = AsyncMock(return_value=mock_explanation_response)

    from src.llm.copilot_provider import CopilotLLMProvider
    provider = CopilotLLMProvider()
    provider._client = mock_client

    event = {"id": "evt-1", "type": "replan", "trigger": "low_battery"}
    result = await provider.generate_explanation(event, ctx)
    assert isinstance(result, Explanation)
    assert "low battery" in result.text.lower()
    assert len(result.alternatives_considered) == 2


@pytest.mark.asyncio
async def test_copilot_provider_explanation_fallback_on_error(ctx):
    from src.llm.copilot_provider import CopilotLLMProvider
    provider = CopilotLLMProvider()
    provider._client = MagicMock()
    provider._client.complete = AsyncMock(side_effect=Exception("SDK error"))

    event = {"id": "evt-1", "type": "replan", "trigger": "low_battery"}
    result = await provider.generate_explanation(event, ctx)
    assert isinstance(result, Explanation)
    assert "Rationale" in result.text
