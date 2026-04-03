import { create } from 'zustand'

interface UIState {
  selectedEntityId: string | null
  activePanel: string | null
  selectEntity: (id: string | null) => void
  setActivePanel: (panel: string | null) => void
}

export const useUIStore = create<UIState>((set) => ({
  selectedEntityId: null,
  activePanel: null,
  selectEntity: (id) => set({ selectedEntityId: id }),
  setActivePanel: (panel) => set({ activePanel: panel }),
}))
