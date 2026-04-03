import { describe, it, expect, vi } from 'vitest'
import { useExplainStore } from '../store/useExplainStore'

describe('useExplainStore', () => {
  it('starts with empty explanations', () => {
    const state = useExplainStore.getState()
    expect(state.explanations).toEqual([])
    expect(state.filter).toBeNull()
    expect(state.wsStatus).toBe('disconnected')
  })

  it('addExplanation prepends to list', () => {
    const store = useExplainStore
    store.getState().addExplanation({
      explanation_id: 'exp-1',
      event_id: 'evt-1',
      entity_id: 'asset-1',
      text: 'Test explanation',
      decision_rationale: 'Test rationale',
      alternatives_considered: ['alt1'],
      created_at: '2025-01-01T00:00:00Z',
    })
    expect(store.getState().explanations).toHaveLength(1)
    expect(store.getState().explanations[0].explanation_id).toBe('exp-1')

    store.getState().addExplanation({
      explanation_id: 'exp-2',
      event_id: 'evt-2',
      entity_id: 'asset-2',
      text: 'Second explanation',
      decision_rationale: 'Second rationale',
      alternatives_considered: [],
      created_at: '2025-01-01T00:01:00Z',
    })
    expect(store.getState().explanations).toHaveLength(2)
    expect(store.getState().explanations[0].explanation_id).toBe('exp-2')
  })

  it('setFilter filters by entity_id', () => {
    const store = useExplainStore
    store.getState().setFilter('asset-1')
    expect(store.getState().filter).toBe('asset-1')
    store.getState().setFilter(null)
    expect(store.getState().filter).toBeNull()
  })
})
