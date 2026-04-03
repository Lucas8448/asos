import { describe, it, expect, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import { createElement } from 'react'
import { usePlanningStore } from '../store/usePlanningStore'
import { PlanningPanel } from '../components/PlanningPanel'

describe('usePlanningStore', () => {
  beforeEach(() => {
    usePlanningStore.setState({
      intentText: '',
      intentLoading: false,
      parsedIntent: null,
      missionPlan: null,
      constraintStatus: null,
    })
  })

  it('initializes with correct defaults', () => {
    const state = usePlanningStore.getState()
    expect(state.intentText).toBe('')
    expect(state.intentLoading).toBe(false)
    expect(state.parsedIntent).toBeNull()
    expect(state.missionPlan).toBeNull()
    expect(state.constraintStatus).toBeNull()
  })

  it('setIntentText updates store', () => {
    const state = usePlanningStore.getState()
    state.setIntentText('Secure alpha quadrant')
    expect(usePlanningStore.getState().intentText).toBe('Secure alpha quadrant')
  })

  it('setParsedIntent stores intent correctly', () => {
    const intent = {
      objectives: [{ type: 'defend', priority: 1 }],
      constraints: [{ type: 'reserve', value: 10 }],
      confidence: 0.9,
    }
    usePlanningStore.getState().setParsedIntent(intent)
    expect(usePlanningStore.getState().parsedIntent).toEqual(intent)
  })
})

describe('PlanningPanel', () => {
  beforeEach(() => {
    usePlanningStore.setState({
      intentText: '',
      intentLoading: false,
      parsedIntent: null,
      missionPlan: null,
      constraintStatus: null,
    })
  })

  it('renders constraint status badges when data is present', () => {
    usePlanningStore.setState({
      constraintStatus: {
        reserve: { satisfied: true, current: 80, required: 50 },
        zoneViolations: 0,
        relayCoverage: true,
      },
    })
    
    render(createElement(PlanningPanel))
    
    const badges = screen.getAllByTestId('constraint-badge')
    expect(badges).toHaveLength(3)
    
    expect(badges[0].textContent).toContain('Reserve: 80/50')
    expect(badges[1].textContent).toContain('Violations: 0')
    expect(badges[2].textContent).toContain('Relay: Covered')
  })
})
