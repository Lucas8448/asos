import React from 'react'
import { useSimStore, deriveTeams } from '../store/useSimStore'
import './TeamPanel.css'

export const TeamPanel: React.FC = () => {
  const assets = useSimStore((state) => state.assets)
  const activeTeamFilter = useSimStore((state) => state.activeTeamFilter)
  const setActiveTeamFilter = useSimStore((state) => state.setActiveTeamFilter)

  const teams = React.useMemo(() => deriveTeams(assets), [assets])

  const handleRowClick = (teamId: string) => {
    setActiveTeamFilter(activeTeamFilter === teamId ? null : teamId)
  }

  return (
    <div className="team-panel-container" data-testid="team-panel">
      <div className="team-panel-header">
        <span>Team Command</span>
        {activeTeamFilter && (
          <span className="team-panel-badge">FILTER: {activeTeamFilter}</span>
        )}
      </div>
      <div className="team-panel-content">
        <table className="team-table">
          <thead>
            <tr>
              <th>Team ID</th>
              <th>Assets</th>
              <th>Avg Battery</th>
              <th>Avg Comms</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {teams.map((team) => (
              <tr
                key={team.teamId}
                data-testid="team-row"
                className={`status-${team.status} ${activeTeamFilter === team.teamId ? 'selected' : ''}`}
                onClick={() => handleRowClick(team.teamId)}
              >
                <td>{team.teamId}</td>
                <td>{team.assetCount}</td>
                <td>{(team.avgBattery * 100).toFixed(0)}%</td>
                <td>{(team.avgComms * 100).toFixed(0)}%</td>
                <td>
                  <span className="status-indicator">{team.status}</span>
                </td>
              </tr>
            ))}
            {teams.length === 0 && (
              <tr>
                <td colSpan={5} style={{ textAlign: 'center', opacity: 0.5 }}>
                  No active teams
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
