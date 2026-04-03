import { useEffect, useState } from 'react'
import {
  fetchMetrics,
  exportMission,
  fetchReplayMissions,
  MetricsResponse,
  CommsTimeseriesPoint,
  SurvivalPoint,
} from '../api/metricsApi'
import './MetricsPanel.css'

export function MetricsPanel() {
  const [missions, setMissions] = useState<string[]>([])
  const [selectedMission, setSelectedMission] = useState<string>('')
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchReplayMissions()
      .then(m => {
        setMissions(m)
        if (m.length > 0) {
          setSelectedMission(m[0])
        }
      })
      .catch(err => {
        console.error('Failed to fetch missions:', err)
        setError('Failed to load missions')
      })
  }, [])

  useEffect(() => {
    if (!selectedMission) return

    let isMounted = true
    setLoading(true)
    setError(null)
    
    fetchMetrics(selectedMission)
      .then(data => {
        if (isMounted) setMetrics(data)
      })
      .catch(err => {
        console.error('Failed to fetch metrics:', err)
        if (isMounted) setError('Failed to load metrics')
      })
      .finally(() => {
        if (isMounted) setLoading(false)
      })

    return () => {
      isMounted = false
    }
  }, [selectedMission])

  const handleExport = () => {
    if (!selectedMission) return
    exportMission(selectedMission).catch(err => {
      console.error('Export failed:', err)
      alert('Export failed')
    })
  }

  return (
    <div className="metrics-panel-container" data-testid="metrics-panel">
      <div className="metrics-header">
        <select
          value={selectedMission}
          onChange={e => setSelectedMission(e.target.value)}
          className="mission-select"
        >
          {missions.length === 0 && <option value="">No missions available</option>}
          {missions.map(m => (
            <option key={m} value={m}>
              {m}
            </option>
          ))}
        </select>
        <button
          className="export-btn"
          data-testid="export-btn"
          onClick={handleExport}
          disabled={!selectedMission}
        >
          Export JSON
        </button>
      </div>

      {loading && <div className="metrics-loading">Loading metrics...</div>}
      {error && <div className="metrics-error">{error}</div>}

      {!loading && !error && metrics && (
        <div className="metrics-content">
          <div className="kpi-grid">
            <KpiCard label="Duration (ticks)" value={metrics.kpis.duration} />
            <KpiCard label="Objectives Done" value={metrics.kpis.objectives_completed} />
            <KpiCard label="Assets Lost" value={metrics.kpis.assets_lost} />
            <KpiCard
              label="Avg Battery"
              value={`${(metrics.kpis.avg_battery_at_completion * 100).toFixed(1)}%`}
            />
            <KpiCard label="Fallback Events" value={metrics.kpis.total_fallback_events} />
            <KpiCard
              label="Comms Quality"
              value={`${(metrics.kpis.avg_comms_quality * 100).toFixed(1)}%`}
            />
          </div>

          <div className="charts-container">
            <div className="chart-box">
              <div className="chart-title">Comms Quality</div>
              <CommsChart data={metrics.comms_ts} />
            </div>
            <div className="chart-box">
              <div className="chart-title">Asset Survival</div>
              <SurvivalChart data={metrics.survival_curve} />
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function KpiCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="kpi-card" data-testid="kpi-card">
      <div className="kpi-value">{value}</div>
      <div className="kpi-label">{label}</div>
    </div>
  )
}

function CommsChart({ data }: { data: CommsTimeseriesPoint[] }) {
  if (!data || data.length === 0) return <div className="no-data">No data</div>

  const maxTick = Math.max(...data.map(d => d.tick), 1)
  const minTick = Math.min(...data.map(d => d.tick), 0)
  
  const width = 100
  const height = 100
  const rangeX = maxTick - minTick || 1

  const points = data
    .map(d => {
      const x = ((d.tick - minTick) / rangeX) * width
      const y = height - d.avg_quality * height
      return `${x},${y}`
    })
    .join(' ')

  return (
    <svg className="inline-chart" viewBox="0 0 100 100" preserveAspectRatio="none" data-testid="comms-chart">
      <polyline points={points} fill="none" stroke="var(--color-accent)" strokeWidth="2" vectorEffect="non-scaling-stroke" />
    </svg>
  )
}

function SurvivalChart({ data }: { data: SurvivalPoint[] }) {
  if (!data || data.length === 0) return <div className="no-data">No data</div>

  const maxTick = Math.max(...data.map(d => d.tick), 1)
  const minTick = Math.min(...data.map(d => d.tick), 0)
  const maxCount = Math.max(...data.map(d => d.active_count), 1)

  const width = 100
  const height = 100
  const rangeX = maxTick - minTick || 1

  const pathPoints = data
    .map(d => {
      const x = ((d.tick - minTick) / rangeX) * width
      const y = height - (d.active_count / maxCount) * height
      return `${x},${y}`
    })
    .join(' ')

  const points = `0,100 ${pathPoints} 100,100`

  return (
    <svg className="inline-chart" viewBox="0 0 100 100" preserveAspectRatio="none" data-testid="survival-chart">
      <polygon points={points} fill="var(--color-accent)" fillOpacity="0.3" stroke="var(--color-accent)" strokeWidth="2" vectorEffect="non-scaling-stroke" />
    </svg>
  )
}
