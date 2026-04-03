const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://localhost:8001'

export async function fetchCommanderStatus(): Promise<{ running: boolean; tick: number; last_summary: Record<string, unknown> }> {
  const res = await fetch(`${API_BASE}/api/v1/commander/status`)
  return res.json()
}

export async function triggerReplan(teamId?: string): Promise<{ replanned: boolean }> {
  const res = await fetch(`${API_BASE}/api/v1/commander/replan`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ team_id: teamId ?? null }),
  })
  return res.json()
}

export async function parseIntent(text: string): Promise<{ objectives: Array<{ type: string }>; constraints: Array<{ type: string; value: number }>; confidence: number }> {
  const res = await fetch(`http://localhost:8002/api/v1/intent/parse`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  })
  return res.json()
}
