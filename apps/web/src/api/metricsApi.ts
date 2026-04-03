const SIM_BASE = import.meta.env.VITE_SIM_BASE ?? 'http://localhost:8000'

export interface MissionKPIs {
  duration: number
  objectives_completed: number
  assets_lost: number
  avg_battery_at_completion: number
  total_fallback_events: number
  avg_comms_quality: number
}

export interface CommsTimeseriesPoint {
  tick: number
  avg_quality: number
}

export interface SurvivalPoint {
  tick: number
  active_count: number
}

export interface MetricsResponse {
  kpis: MissionKPIs
  comms_ts: CommsTimeseriesPoint[]
  survival_curve: SurvivalPoint[]
}

export async function fetchMetrics(missionId: string): Promise<MetricsResponse> {
  const res = await fetch(`${SIM_BASE}/api/v1/metrics/${missionId}`)
  if (!res.ok) throw new Error(`Metrics fetch failed: ${res.status}`)
  return res.json()
}

export async function exportMission(missionId: string): Promise<void> {
  const res = await fetch(`${SIM_BASE}/api/v1/replay/export?mission_id=${missionId}`, {
    method: 'POST',
  })
  if (!res.ok) throw new Error(`Export failed: ${res.status}`)
  const blob = await res.blob()
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${missionId}-export.json`
  a.click()
  URL.revokeObjectURL(url)
}

export async function fetchReplayMissions(): Promise<string[]> {
  const res = await fetch(`${SIM_BASE}/api/v1/replay/missions`)
  return res.json()
}
