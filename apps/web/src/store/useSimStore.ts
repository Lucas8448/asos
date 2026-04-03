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
  setAssets: (assets: AssetState[]) => void
  setTick: (tick: number) => void
  setStatus: (status: SimState['status']) => void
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
  setAssets: (assets) => set({ assets }),
  setTick: (tick) => set({ tick }),
  setStatus: (status) => set({ status }),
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
              id: a.asset_id ?? a.id,
              team_id: a.team_id ?? '',
              asset_class: a.asset_class ?? 'scout',
              position: a.position ?? { x: 0, y: 0 },
              heading: a.heading ?? 0,
              speed: a.speed ?? 0,
              battery: a.battery ?? 1,
              comms_quality: a.comms_quality ?? 1,
              state: a.state ?? 'idle',
            })),
            contacts: data.contacts ?? [],
            status: 'running',
          })
        }
      } catch {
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
