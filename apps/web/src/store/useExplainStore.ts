import { create } from 'zustand'

export interface ExplanationEntry {
  explanation_id: string
  event_id: string
  entity_id: string
  text: string
  decision_rationale: string
  alternatives_considered: string[]
  created_at: string
}

interface ExplainState {
  explanations: ExplanationEntry[]
  filter: string | null
  wsStatus: 'connecting' | 'connected' | 'disconnected' | 'error'
  addExplanation: (entry: ExplanationEntry) => void
  setFilter: (entityId: string | null) => void
  connect: (url: string) => void
  disconnect: () => void
}

let ws: WebSocket | null = null

export const useExplainStore = create<ExplainState>((set, get) => ({
  explanations: [],
  filter: null,
  wsStatus: 'disconnected',
  addExplanation: (entry) =>
    set((state) => ({
      explanations: [entry, ...state.explanations].slice(0, 200),
    })),
  setFilter: (entityId) => set({ filter: entityId }),
  connect: (url: string) => {
    if (ws) ws.close()
    set({ wsStatus: 'connecting' })
    ws = new WebSocket(url)
    ws.onopen = () => set({ wsStatus: 'connected' })
    ws.onclose = () => set({ wsStatus: 'disconnected' })
    ws.onerror = () => set({ wsStatus: 'error' })
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data) as ExplanationEntry
        get().addExplanation(data)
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
