import TheaterMap from './components/TheaterMap'
import { TeamPanel } from './components/TeamPanel'
import { PlanningPanel } from './components/PlanningPanel'
import { ExplainabilityPanel } from './components/ExplainabilityPanel'
import { ReplayPanel } from './components/ReplayPanel'
import { MetricsPanel } from './components/MetricsPanel'
import './App.css'

const PANELS = [
  { id: 'live-theater', label: 'Live Theater' },
  { id: 'team-command', label: 'Team Command' },
  { id: 'mission-planning', label: 'Mission Planning' },
  { id: 'explainability', label: 'Explainability' },
  { id: 'replay', label: 'Replay' },
  { id: 'metrics', label: 'Metrics' },
  { id: 'alerts', label: 'Alerts' },
  { id: 'swarm-roster', label: 'Swarm Roster' },
] as const

function PanelSlot({ id, label }: { id: string; label: string }) {
  if (id === 'live-theater') {
    return (
      <section className="panel" data-panel={id}>
        <TheaterMap />
      </section>
    )
  }

  if (id === 'team-command') {
    return (
      <section className="panel" data-panel={id}>
        <TeamPanel />
      </section>
    )
  }

  if (id === 'mission-planning') {
    return (
      <section className="panel" data-panel={id}>
        <PlanningPanel />
      </section>
    )
  }

  if (id === 'explainability') {
    return (
      <section className="panel" data-panel={id}>
        <ExplainabilityPanel />
      </section>
    )
  }

  if (id === 'replay') {
    return (
      <section className="panel" data-panel={id}>
        <ReplayPanel />
      </section>
    )
  }

  if (id === 'metrics') {
    return (
      <section className="panel" data-panel={id}>
        <MetricsPanel />
      </section>
    )
  }

  return (
    <section className="panel" data-panel={id}>
      <header className="panel-header">{label}</header>
      <div className="panel-body">
        <span className="panel-placeholder">{label}</span>
      </div>
    </section>
  )
}

export default function App() {
  return (
    <div className="app-layout">
      <header className="app-header">
        <h1 className="app-title">ASOS</h1>
        <span className="app-subtitle">Autonomous Swarm Orchestrator Sandbox</span>
      </header>
      <main className="grid-container">
        {PANELS.map((p) => (
          <PanelSlot key={p.id} id={p.id} label={p.label} />
        ))}
      </main>
    </div>
  )
}
