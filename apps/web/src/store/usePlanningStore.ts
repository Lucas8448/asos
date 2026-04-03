import { create } from 'zustand'

export interface ObjectiveSpec {
  type: string
  sector?: string
  priority: number
}

export interface ConstraintSpec {
  type: string
  value: number
}

export interface StructuredIntent {
  objectives: ObjectiveSpec[]
  constraints: ConstraintSpec[]
  confidence: number
}

export interface TeamAssignmentView {
  teamId: string
  objectiveIds: string[]
  assetCount: number
}

export interface MissionPlanView {
  missionId: string
  teamAssignments: TeamAssignmentView[]
  unassignedObjectives: string[]
}

export interface ConstraintStatus {
  reserve: { satisfied: boolean; current: number; required: number }
  zoneViolations: number
  relayCoverage: boolean
}

export interface PlanningState {
  intentText: string
  intentLoading: boolean
  parsedIntent: StructuredIntent | null
  missionPlan: MissionPlanView | null
  constraintStatus: ConstraintStatus | null
  setIntentText: (text: string) => void
  setIntentLoading: (loading: boolean) => void
  setParsedIntent: (intent: StructuredIntent | null) => void
  setMissionPlan: (plan: MissionPlanView | null) => void
  setConstraintStatus: (status: ConstraintStatus | null) => void
}

export const usePlanningStore = create<PlanningState>((set) => ({
  intentText: '',
  intentLoading: false,
  parsedIntent: null,
  missionPlan: null,
  constraintStatus: null,
  setIntentText: (text) => set({ intentText: text }),
  setIntentLoading: (loading) => set({ intentLoading: loading }),
  setParsedIntent: (intent) => set({ parsedIntent: intent }),
  setMissionPlan: (plan) => set({ missionPlan: plan }),
  setConstraintStatus: (status) => set({ constraintStatus: status }),
}))
