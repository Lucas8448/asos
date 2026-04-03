import { describe, it, expect } from 'vitest'
import { useSimStore } from '../store/useSimStore'
import { useMissionStore } from '../store/useMissionStore'
import { useUIStore } from '../store/useUIStore'

describe('Zustand stores initialize empty', () => {
  it('useSimStore starts with empty assets and idle status', () => {
    const state = useSimStore.getState()
    expect(state.assets).toEqual([])
    expect(state.contacts).toEqual([])
    expect(state.tick).toBe(0)
    expect(state.status).toBe('idle')
    expect(state.wsStatus).toBe('disconnected')
  })

  it('useMissionStore starts with no mission', () => {
    const state = useMissionStore.getState()
    expect(state.mission_id).toBeNull()
    expect(state.objectives).toEqual([])
    expect(state.teams).toEqual([])
  })

  it('useUIStore starts with nothing selected', () => {
    const state = useUIStore.getState()
    expect(state.selectedEntityId).toBeNull()
    expect(state.activePanel).toBeNull()
  })
})
