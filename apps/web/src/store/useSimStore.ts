import { create } from 'zustand'

export interface AssetState {
  id: string
  team_id: string
  class: 'scout' | 'relay' | 'observer'
  lat: number
  lon: number
  heading: number
  speed: number
  battery: number
  status: string
}

interface SimState {
  assets: AssetState[]
  tick: number
  status: 'idle' | 'running' | 'paused' | 'complete'
  setAssets: (assets: AssetState[]) => void
  setTick: (tick: number) => void
  setStatus: (status: SimState['status']) => void
}

export const useSimStore = create<SimState>((set) => ({
  assets: [],
  tick: 0,
  status: 'idle',
  setAssets: (assets) => set({ assets }),
  setTick: (tick) => set({ tick }),
  setStatus: (status) => set({ status }),
}))
