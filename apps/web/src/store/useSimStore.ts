import { create } from 'zustand'

export interface AssetState {
  id: string
  team_id: string
  asset_class: 'scout' | 'relay' | 'observer'
  position: { x: number; y: number }
  heading: number
  speed: number
  battery: number
  comms_quality: number
  state: string
}

export interface ContactState {
  id: string
  pos: { x: number; y: number }
  asset_class: string
  confidence: number
}

interface SimState {
  assets: AssetState[]
  contacts: ContactState[]
  tick: number
  status: 'idle' | 'running' | 'paused' | 'complete'
  wsStatus: 'connecting' | 'connected' | 'disconnected' | 'error'
  activeTeamFilter: string | null
  replayMode: boolean
  replaySessionId: string | null
  replayTick: number
  replayTotalFrames: number
  setActiveTeamFilter: (teamId: string | null) => void
  setAssets: (assets: AssetState[]) => void
  setTick: (tick: number) => void
  setStatus: (status: SimState['status']) => void
  setReplayMode: (mode: boolean) => void
  setReplaySession: (sessionId: string | null, totalFrames?: number) => void
  setReplayTick: (tick: number) => void
  connect: (url: string) => void
  disconnect: () => void
}

let ws: WebSocket | null = null

export const useSimStore = create<SimState>((set) => ({
  assets: [],
  contacts: [],
  tick: 0,
  status: 'idle',
  wsStatus: 'disconnected',
  activeTeamFilter: null,
  replayMode: false,
  replaySessionId: null,
  replayTick: 0,
  replayTotalFrames: 0,
  setActiveTeamFilter: (teamId) => set({ activeTeamFilter: teamId }),
  setAssets: (assets) => set({ assets }),
  setTick: (tick) => set({ tick }),
  setStatus: (status) => set({ status }),
  setReplayMode: (mode) => set({ replayMode: mode }),
  setReplaySession: (sessionId, totalFrames = 0) => set({ replaySessionId: sessionId, replayTotalFrames: totalFrames }),
  setReplayTick: (tick) => set({ replayTick: tick }),
  connect: (url: string) => {
    if (ws) ws.close()
    set({ wsStatus: 'connecting' })
    ws = new WebSocket(url)
    ws.onopen = () => set({ wsStatus: 'connected' })
    ws.onclose = () => set({ wsStatus: 'disconnected' })
    ws.onerror = () => set({ wsStatus: 'error' })
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        if (data.type === 'tick' || data.type === 'snapshot') {
          set({
            tick: data.tick,
            assets: (data.assets ?? []).map((a: Record<string, unknown>) => ({
              id: String(a.asset_id ?? a.id ?? ''),
              team_id: String(a.team_id ?? ''),
              asset_class: (a.asset_class as 'scout' | 'relay' | 'observer') ?? 'scout',
              position: (a.position as { x: number; y: number }) ?? { x: 0, y: 0 },
              heading: Number(a.heading ?? 0),
              speed: Number(a.speed ?? 0),
              battery: Number(a.battery ?? 1),
              comms_quality: Number(a.comms_quality ?? 1),
              state: String(a.state ?? 'idle'),
            })),
            contacts: (data.contacts ?? []).map((c: Record<string, unknown>) => ({
              id: String(c.id ?? ''),
              pos: (c.pos as { x: number; y: number }) ?? { x: 0, y: 0 },
              asset_class: String(c.asset_class ?? ''),
              confidence: Number(c.confidence ?? 0),
            })),
            status: 'running',
          })
        }
      } catch (err) {
        console.error(err)
      }
    }
  },
  disconnect: () => {
    if (ws) {
      ws.close()
      ws = null
    }
    set({ wsStatus: 'disconnected' })
  },
}))

export interface TeamSnapshot {
  teamId: string
  role: string
  assetCount: number
  avgBattery: number
  avgComms: number
  status: 'nominal' | 'degraded' | 'critical'
  assetIds: string[]
}

export function deriveTeams(assets: AssetState[]): TeamSnapshot[] {
  const teamsMap = new Map<string, AssetState[]>()
  
  for (const asset of assets) {
    if (!asset.team_id) continue
    if (!teamsMap.has(asset.team_id)) {
      teamsMap.set(asset.team_id, [])
    }
    teamsMap.get(asset.team_id)!.push(asset)
  }

  const teams: TeamSnapshot[] = []
  
  for (const [teamId, teamAssets] of Array.from(teamsMap.entries())) {
    if (teamAssets.length === 0) continue

    let totalBattery = 0
    let totalComms = 0
    let lostLinkCount = 0
    const assetIds: string[] = []

    for (const asset of teamAssets) {
      totalBattery += asset.battery
      totalComms += asset.comms_quality
      if (asset.state === 'lost_link') {
        lostLinkCount++
      }
      assetIds.push(asset.id)
    }

    const avgBattery = totalBattery / teamAssets.length
    const avgComms = totalComms / teamAssets.length

    let status: 'nominal' | 'degraded' | 'critical' = 'nominal'
    if (lostLinkCount >= 2) {
      status = 'critical'
    } else if (avgBattery < 0.3 || avgComms < 0.5) {
      status = 'degraded'
    }

    teams.push({
      teamId,
      role: 'search',
      assetCount: teamAssets.length,
      avgBattery,
      avgComms,
      status,
      assetIds
    })
  }

  return teams.sort((a, b) => a.teamId.localeCompare(b.teamId))
}
