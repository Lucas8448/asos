import { describe, it, expect, vi, beforeEach } from 'vitest'

describe('MetricsPanel', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({
      ok: true,
      json: () => Promise.resolve([]),
    }))
  })

  it('metricsApi fetchMetrics returns structured data', async () => {
    const mockData = {
      kpis: { duration: 100, objectives_completed: 3, assets_lost: 1, avg_battery_at_completion: 0.7, total_fallback_events: 5, avg_comms_quality: 0.85 },
      comms_ts: [{ tick: 0, avg_quality: 1.0 }],
      survival_curve: [{ tick: 0, active_count: 10 }],
    }
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({
      ok: true,
      json: () => Promise.resolve(mockData),
    }))
    
    const { fetchMetrics } = await import('../api/metricsApi')
    const result = await fetchMetrics('test-mission')
    expect(result.kpis.duration).toBe(100)
    expect(result.comms_ts).toHaveLength(1)
    expect(result.survival_curve).toHaveLength(1)
  })

  it('metricsApi fetchMetrics throws on error', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({
      ok: false,
      status: 404,
    }))
    
    const { fetchMetrics } = await import('../api/metricsApi')
    await expect(fetchMetrics('nonexistent')).rejects.toThrow()
  })
})
