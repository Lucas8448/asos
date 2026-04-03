import { useEffect, useRef, useCallback } from 'react'
import { useSimStore } from '../store/useSimStore'
import { useMissionStore } from '../store/useMissionStore'

const WS_URL = import.meta.env.VITE_WS_URL ?? 'ws://localhost:8000/ws'

type MessageHandler = (data: Record<string, unknown>) => void

const messageHandlers: Record<string, MessageHandler> = {
  telemetry: (data) => {
    const store = useSimStore.getState()
    store.setAssets(data.assets as typeof store.assets)
    if (typeof data.tick === 'number') store.setTick(data.tick)
  },
  sim_status: (data) => {
    useSimStore.getState().setStatus(data.status as 'idle' | 'running' | 'paused' | 'complete')
  },
  mission_update: (data) => {
    const store = useMissionStore.getState()
    if (data.mission_id && data.name) {
      store.setMission(data.mission_id as string, data.name as string)
    }
    if (Array.isArray(data.objectives)) store.setObjectives(data.objectives)
    if (Array.isArray(data.teams)) store.setTeams(data.teams)
  },
}

export function useWebSocket() {
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimer = useRef<ReturnType<typeof setTimeout>>(undefined)

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return

    const ws = new WebSocket(WS_URL)

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data) as { type: string } & Record<string, unknown>
        const handler = messageHandlers[msg.type]
        if (handler) handler(msg)
      } catch {
        /* ignore malformed messages */
      }
    }

    ws.onclose = () => {
      wsRef.current = null
      reconnectTimer.current = setTimeout(connect, 3000)
    }

    ws.onerror = () => ws.close()

    wsRef.current = ws
  }, [])

  useEffect(() => {
    connect()
    return () => {
      clearTimeout(reconnectTimer.current)
      wsRef.current?.close()
    }
  }, [connect])

  return wsRef
}
