import pytest
from src.llm.mock_provider import MockLLMProvider
from src.models import MissionContext, StructuredIntent, Explanation


@pytest.fixture
def provider():
    return MockLLMProvider()


@pytest.fixture
def ctx():
    return MissionContext(mission_id="m1", active_teams=["t1"], asset_count=30, current_tick=0, active_constraints=[])


@pytest.mark.asyncio
async def test_parse_search_intent(provider, ctx):
    result = await provider.parse_intent("Search sector B2-D4", ctx)
    assert isinstance(result, StructuredIntent)
    assert any(o.type == "search" for o in result.objectives)
    assert result.objectives[0].sector == "B2-D4"
    assert result.confidence == 0.95


@pytest.mark.asyncio
async def test_parse_relay_intent(provider, ctx):
    result = await provider.parse_intent("maintain relay coverage", ctx)
    assert any(o.type == "relay" for o in result.objectives)


@pytest.mark.asyncio
async def test_parse_reserve_constraint(provider, ctx):
    result = await provider.parse_intent("Search sector B2, keep 30% reserve", ctx)
    assert any(c.min_reserve == 0.30 for c in result.constraints)


@pytest.mark.asyncio
async def test_parse_combined_intent(provider, ctx):
    result = await provider.parse_intent("Search sector B2-D4, maintain relay, keep 30% reserve", ctx)
    types = [o.type for o in result.objectives]
    assert "search" in types
    assert "relay" in types
    assert any(c.min_reserve == 0.30 for c in result.constraints)


@pytest.mark.asyncio
async def test_parse_empty_defaults_to_search(provider, ctx):
    result = await provider.parse_intent("do something", ctx)
    assert len(result.objectives) >= 1
    assert result.objectives[0].type == "search"


@pytest.mark.asyncio
async def test_generate_explanation(provider, ctx):
    event = {"id": "evt-1", "type": "replan", "trigger": "low_battery", "entity_id": "asset-1"}
    result = await provider.generate_explanation(event, ctx)
    assert isinstance(result, Explanation)
    assert "Rationale" in result.text
    assert "replan" in result.decision_rationale
    assert len(result.alternatives_considered) > 0


@pytest.mark.asyncio
async def test_explanation_has_event_id(provider, ctx):
    event = {"id": "evt-99", "type": "alert", "trigger": "comms_loss"}
    result = await provider.generate_explanation(event, ctx)
    assert result.event_id == "evt-99"
