import { describe, it, expect } from 'vitest'
import { useSimStore, deriveTeams, AssetState } from '../store/useSimStore'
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
    expect(state.activeTeamFilter).toBeNull()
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

describe('Team derivation and filtering', () => {
  const createMockAsset = (id: string, team_id: string, overrides: Partial<AssetState> = {}): AssetState => ({
    id,
    team_id,
    asset_class: 'scout',
    position: { x: 0, y: 0 },
    heading: 0,
    speed: 0,
    battery: 1,
    comms_quality: 1,
    state: 'idle',
    ...overrides
  })

  it('deriveTeams groups assets correctly', () => {
    const assets = [
      createMockAsset('A1', 'T1'),
      createMockAsset('A2', 'T1'),
      createMockAsset('A3', 'T2'),
      createMockAsset('A4', 'T2'),
      createMockAsset('A5', 'T2'),
      createMockAsset('A6', 'T3'),
      createMockAsset('A7', 'T3'),
      createMockAsset('A8', 'T3'),
      createMockAsset('A9', 'T3'),
    ]

    const teams = deriveTeams(assets)
    expect(teams.length).toBe(3)
    expect(teams.find(t => t.teamId === 'T1')?.assetCount).toBe(2)
    expect(teams.find(t => t.teamId === 'T2')?.assetCount).toBe(3)
    expect(teams.find(t => t.teamId === 'T3')?.assetCount).toBe(4)
  })

  it('deriveTeams returns degraded when avgBattery < 0.3', () => {
    const assets = [
      createMockAsset('A1', 'T1', { battery: 0.1 }),
      createMockAsset('A2', 'T1', { battery: 0.2 }),
    ]
    const teams = deriveTeams(assets)
    expect(teams[0].status).toBe('degraded')
  })

  it('deriveTeams returns critical when 2+ assets have state lost_link', () => {
    const assets = [
      createMockAsset('A1', 'T1', { state: 'lost_link' }),
      createMockAsset('A2', 'T1', { state: 'lost_link' }),
      createMockAsset('A3', 'T1', { state: 'idle' }),
    ]
    const teams = deriveTeams(assets)
    expect(teams[0].status).toBe('critical')
  })

  it('activeTeamFilter toggle works', () => {
    useSimStore.setState({ activeTeamFilter: null })
    const { setActiveTeamFilter } = useSimStore.getState()
    
    setActiveTeamFilter('team-alpha')
    expect(useSimStore.getState().activeTeamFilter).toBe('team-alpha')
    
    setActiveTeamFilter(null)
    expect(useSimStore.getState().activeTeamFilter).toBeNull()
  })
})
