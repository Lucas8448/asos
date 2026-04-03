import { describe, it, expect } from 'vitest'
import { useSimStore } from '../store/useSimStore'

describe('useSimStore Replay Mode', () => {
  it('starts with replay fields at default values', () => {
    const state = useSimStore.getState()
    expect(state.replayMode).toBe(false)
    expect(state.replaySessionId).toBeNull()
    expect(state.replayTick).toBe(0)
    expect(state.replayTotalFrames).toBe(0)
  })

  it('setReplayMode changes replayMode', () => {
    const store = useSimStore
    store.getState().setReplayMode(true)
    expect(store.getState().replayMode).toBe(true)
    
    store.getState().setReplayMode(false)
    expect(store.getState().replayMode).toBe(false)
  })

  it('setReplaySession sets sessionId and totalFrames', () => {
    const store = useSimStore
    store.getState().setReplaySession('ses-123', 100)
    expect(store.getState().replaySessionId).toBe('ses-123')
    expect(store.getState().replayTotalFrames).toBe(100)

    store.getState().setReplaySession(null)
    expect(store.getState().replaySessionId).toBeNull()
    expect(store.getState().replayTotalFrames).toBe(0)
  })
})
