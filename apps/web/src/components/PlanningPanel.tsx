import { useState } from 'react'
import { usePlanningStore } from '../store/usePlanningStore'
import { parseIntent, triggerReplan } from '../api/planningApi'
import './PlanningPanel.css'

export function PlanningPanel() {
  const {
    intentText,
    intentLoading,
    parsedIntent,
    missionPlan,
    constraintStatus,
    setIntentText,
    setIntentLoading,
    setParsedIntent,
  } = usePlanningStore()

  const [confirmOpen, setConfirmOpen] = useState(false)

  const handleParse = async () => {
    if (!intentText.trim()) return
    setIntentLoading(true)
    try {
      const result = await parseIntent(intentText)
      setParsedIntent(result as unknown as import('../store/usePlanningStore').StructuredIntent)
    } catch (e) {
      console.error(e)
    } finally {
      setIntentLoading(false)
    }
  }

  const handleForceReplan = async () => {
    setConfirmOpen(false)
    try {
      await triggerReplan()
    } catch (e) {
      console.error(e)
    }
  }

  return (
    <div className="planning-panel" data-testid="planning-panel">
      <div className="planning-section">
        <h3>Intent Input</h3>
        <textarea
          className="intent-textarea"
          data-testid="intent-textarea"
          value={intentText}
          onChange={(e) => setIntentText(e.target.value)}
          placeholder="Enter mission intent..."
        />
        <button
          className="btn-primary"
          data-testid="parse-intent-btn"
          onClick={handleParse}
          disabled={intentLoading || !intentText.trim()}
        >
          {intentLoading ? 'Parsing...' : 'Parse Intent'}
        </button>
      </div>

      <div className="planning-section">
        <h3>Mission Plan Summary</h3>
        <div className="mission-plan-summary">
          {!missionPlan ? (
            <div className="empty-plan">No active plan</div>
          ) : (
            <div>
              {missionPlan.teamAssignments.map((ta) => (
                <div key={ta.teamId} className="team-assignment">
                  <span className="team-assignment-header">Team {ta.teamId}:</span> {ta.assetCount} assets, {ta.objectiveIds.length} objectives
                </div>
              ))}
              {missionPlan.unassignedObjectives.length > 0 && (
                <div style={{ marginTop: '4px', color: '#ef4444' }}>
                  Unassigned Objectives: {missionPlan.unassignedObjectives.join(', ')}
                </div>
              )}
            </div>
          )}

          {constraintStatus && (
            <div className="constraint-badges">
              <span
                className={`badge ${constraintStatus.reserve.satisfied ? 'green' : 'red'}`}
                data-testid="constraint-badge"
              >
                Reserve: {constraintStatus.reserve.current}/{constraintStatus.reserve.required}
              </span>
              <span
                className={`badge ${constraintStatus.zoneViolations === 0 ? 'green' : 'red'}`}
                data-testid="constraint-badge"
              >
                Violations: {constraintStatus.zoneViolations}
              </span>
              <span
                className={`badge ${constraintStatus.relayCoverage ? 'green' : 'amber'}`}
                data-testid="constraint-badge"
              >
                Relay: {constraintStatus.relayCoverage ? 'Covered' : 'Uncovered'}
              </span>
            </div>
          )}
        </div>
      </div>

      <div className="planning-section" style={{ marginTop: 'auto' }}>
        <h3>Override Controls</h3>
        <button
          className="btn-danger"
          data-testid="force-replan-btn"
          onClick={() => setConfirmOpen(true)}
        >
          Force Replan
        </button>
      </div>

      {confirmOpen && (
        <div className="dialog-overlay" data-testid="confirm-dialog">
          <div className="dialog-content">
            <h3>Confirm Replan</h3>
            <p style={{ margin: 0 }}>Are you sure you want to force a replan?</p>
            <div className="dialog-actions">
              <button className="btn-secondary" onClick={() => setConfirmOpen(false)}>
                Cancel
              </button>
              <button className="btn-danger" onClick={handleForceReplan}>
                Confirm
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
