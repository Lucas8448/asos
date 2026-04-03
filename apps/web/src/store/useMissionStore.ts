import { create } from 'zustand'

export interface Objective {
  id: string
  type: string
  sector: string
  status: string
}

export interface Team {
  id: string
  name: string
  role: string
  asset_ids: string[]
}

interface MissionState {
  mission_id: string | null
  name: string
  objectives: Objective[]
  teams: Team[]
  setMission: (id: string, name: string) => void
  setObjectives: (objectives: Objective[]) => void
  setTeams: (teams: Team[]) => void
}

export const useMissionStore = create<MissionState>((set) => ({
  mission_id: null,
  name: '',
  objectives: [],
  teams: [],
  setMission: (id, name) => set({ mission_id: id, name }),
  setObjectives: (objectives) => set({ objectives }),
  setTeams: (teams) => set({ teams }),
}))
