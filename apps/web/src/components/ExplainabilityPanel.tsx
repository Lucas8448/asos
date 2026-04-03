import { useEffect, useState } from 'react'
import { useExplainStore } from '../store/useExplainStore'
import './ExplainabilityPanel.css'

export function ExplainabilityPanel() {
  const { explanations, filter, wsStatus, connect, disconnect, setFilter } =
    useExplainStore()
  const [expandedId, setExpandedId] = useState<string | null>(null)

  useEffect(() => {
    connect('ws://localhost:8002/ws/explanations')
    return () => disconnect()
  }, [connect, disconnect])

  const filtered = filter
    ? explanations.filter((e) => e.entity_id === filter)
    : explanations

  const handleRequestExplanation = async (eventId: string) => {
    try {
      await fetch('http://localhost:8002/api/v1/explain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ event: { id: eventId, type: 'manual_request' }, context: {} }),
      })
    } catch (err) {
      console.error(err)
    }
  }

  return (
    <div className="explain-panel" data-testid="explain-panel">
      <div className="explain-header">
        <h3>Explainability</h3>
        <span className={`ws-badge ${wsStatus}`}>{wsStatus}</span>
        {filter && (
          <button className="btn-clear-filter" onClick={() => setFilter(null)}>
            Clear Filter
          </button>
        )}
      </div>
      <div className="explain-feed">
        {filtered.length === 0 ? (
          <div className="explain-empty">No explanations yet</div>
        ) : (
          filtered.map((entry) => (
            <div
              key={entry.explanation_id}
              className="explanation-card"
              data-testid="explanation-card"
            >
              <div className="card-top">
                <span className="event-badge">{entry.event_id || 'event'}</span>
                <span className="card-time">
                  {entry.created_at
                    ? new Date(entry.created_at).toLocaleTimeString()
                    : ''}
                </span>
              </div>
              <p className="card-text">{entry.text}</p>
              <button
                className="btn-expand"
                data-testid="rationale-expand-btn"
                onClick={() =>
                  setExpandedId(
                    expandedId === entry.explanation_id
                      ? null
                      : entry.explanation_id
                  )
                }
              >
                {expandedId === entry.explanation_id
                  ? 'Hide Rationale'
                  : 'Show Rationale'}
              </button>
              {expandedId === entry.explanation_id && (
                <div
                  className="rationale-content"
                  data-testid="rationale-content"
                >
                  <p>
                    <strong>Rationale:</strong> {entry.decision_rationale}
                  </p>
                  {entry.alternatives_considered.length > 0 && (
                    <div>
                      <strong>Alternatives:</strong>
                      <ul>
                        {entry.alternatives_considered.map((alt, i) => (
                          <li key={i}>{alt}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  )
}
