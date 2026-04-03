import { useEffect, useState } from 'react'
import {
  fetchReplayMissions,
  startReplay,
  pauseReplay,
  resumeReplay,
  seekReplay,
  getReplayStatus,
} from '../api/replayApi'
import { useSimStore } from '../store/useSimStore'
import './ReplayPanel.css'

export function ReplayPanel() {
  const [missions, setMissions] = useState<string[]>([])
  const [selectedMission, setSelectedMission] = useState<string>('')
  const [speed, setSpeed] = useState<number>(1)
  const [isPlaying, setIsPlaying] = useState(false)
  const [deterministic, setDeterministic] = useState(false)

  const {
    replayMode,
    replaySessionId,
    replayTick,
    replayTotalFrames,
    setReplayMode,
    setReplaySession,
    setReplayTick,
  } = useSimStore()

  useEffect(() => {
    fetchReplayMissions()
      .then((m) => {
        setMissions(m)
        if (m.length > 0) {
          setSelectedMission(m[0])
        }
      })
      .catch((err) => {
        console.error('Failed to fetch replay missions:', err)
      })
  }, [])

  useEffect(() => {
    if (!replayMode || !replaySessionId || !isPlaying) return

    const intervalId = setInterval(() => {
      getReplayStatus(replaySessionId)
        .then((status) => {
          setReplayTick(status.current_tick)
          setIsPlaying(!status.paused)
        })
        .catch((err) => {
          console.error('Failed to get replay status:', err)
        })
    }, 1000)

    return () => clearInterval(intervalId)
  }, [replayMode, replaySessionId, isPlaying, setReplayTick])

  const handlePlay = async () => {
    if (!selectedMission) return

    try {
      if (replayMode && replaySessionId && !isPlaying) {
        await resumeReplay(replaySessionId)
        setIsPlaying(true)
      } else {
        const res = await startReplay(selectedMission, speed)
        setReplaySession(res.session_id, res.total_frames)
        setReplayMode(true)
        setDeterministic(res.deterministic)
        setIsPlaying(true)
      }
    } catch (err) {
      console.error('Failed to play replay:', err)
    }
  }

  const handlePause = async () => {
    if (!replaySessionId) return
    try {
      await pauseReplay(replaySessionId)
      setIsPlaying(false)
    } catch (err) {
      console.error('Failed to pause replay:', err)
    }
  }

  const handleSeek = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const tick = Number(e.target.value)
    setReplayTick(tick)

    if (!replaySessionId) return
    try {
      await seekReplay(replaySessionId, tick)
    } catch (err) {
      console.error('Failed to seek replay:', err)
    }
  }

  return (
    <div className="replay-panel-container" data-testid="replay-panel">
      <div className="replay-header">
        <select
          value={selectedMission}
          onChange={(e) => setSelectedMission(e.target.value)}
          className="mission-select"
          data-testid="mission-selector"
        >
          {missions.length === 0 && <option value="">No missions available</option>}
          {missions.map((m) => (
            <option key={m} value={m}>
              {m}
            </option>
          ))}
        </select>
        <select
          value={speed}
          onChange={(e) => setSpeed(Number(e.target.value))}
          className="speed-select"
        >
          <option value={1}>1x</option>
          <option value={5}>5x</option>
          <option value={10}>10x</option>
        </select>
      </div>

      <div className="replay-controls">
        <button
          className="action-btn"
          data-testid="replay-play-btn"
          onClick={handlePlay}
          disabled={!selectedMission || isPlaying}
        >
          Play
        </button>
        <button
          className="action-btn"
          data-testid="replay-pause-btn"
          onClick={handlePause}
          disabled={!replaySessionId || !isPlaying}
        >
          Pause
        </button>
        <input
          type="range"
          className="seek-slider"
          data-testid="replay-seek-slider"
          min={0}
          max={replayTotalFrames}
          value={replayTick}
          onChange={handleSeek}
          disabled={!replayMode}
        />
      </div>

      <div className="replay-status-bar">
        <div data-testid="replay-tick-display">
          Tick: {replayTick} / {replayTotalFrames}
        </div>
        <div data-testid="replay-mode-badge" className="deterministic-badge">
          Deterministic: {deterministic ? 'YES' : 'NO'}
        </div>
      </div>
    </div>
  )
}
