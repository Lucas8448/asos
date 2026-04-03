const SIM_BASE = import.meta.env.VITE_SIM_BASE ?? 'http://localhost:8000'

export async function fetchReplayMissions(): Promise<string[]> {
  const res = await fetch(`${SIM_BASE}/api/v1/replay/missions`)
  if (!res.ok) throw new Error(`Failed to fetch missions: ${res.status}`)
  return res.json()
}

export async function startReplay(
  missionId: string,
  speed: number
): Promise<{ session_id: string; mission_id: string; total_frames: number; deterministic: boolean }> {
  const res = await fetch(`${SIM_BASE}/api/v1/replay/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mission_id: missionId, speed }),
  })
  if (!res.ok) throw new Error(`Failed to start replay: ${res.status}`)
  return res.json()
}

export async function pauseReplay(sessionId: string): Promise<void> {
  const res = await fetch(`${SIM_BASE}/api/v1/replay/${sessionId}/pause`, {
    method: 'POST',
  })
  if (!res.ok) throw new Error(`Failed to pause replay: ${res.status}`)
}

export async function resumeReplay(sessionId: string): Promise<void> {
  const res = await fetch(`${SIM_BASE}/api/v1/replay/${sessionId}/resume`, {
    method: 'POST',
  })
  if (!res.ok) throw new Error(`Failed to resume replay: ${res.status}`)
}

export async function seekReplay(sessionId: string, tick: number): Promise<void> {
  const res = await fetch(`${SIM_BASE}/api/v1/replay/${sessionId}/seek`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ tick }),
  })
  if (!res.ok) throw new Error(`Failed to seek replay: ${res.status}`)
}

export async function getReplayStatus(
  sessionId: string
): Promise<{
  session_id: string
  mission_id: string
  total_frames: number
  current_tick: number
  speed: number
  paused: boolean
  deterministic: boolean
}> {
  const res = await fetch(`${SIM_BASE}/api/v1/replay/${sessionId}/status`)
  if (!res.ok) throw new Error(`Failed to get replay status: ${res.status}`)
  return res.json()
}
