export interface Mission {
  id: string;
  name: string;
  status: "draft" | "active" | "completed" | "failed";
  seed: number;
  created_at: number;
  updated_at: number;
}

export interface Objective {
  id: string;
  mission_id: string;
  type: string;
  description: string;
  region: { x1: number; y1: number; x2: number; y2: number };
  priority: number;
  status: string;
}

export interface Constraint {
  id: string;
  mission_id: string;
  type: "battery_reserve" | "no_fly" | "comms_range";
  params: Record<string, unknown>;
  is_hard: boolean;
}

export interface Phase {
  id: string;
  mission_id: string;
  sequence: number;
  name: string;
  status: string;
  started_at: number | null;
  ended_at: number | null;
}

export interface Team {
  id: string;
  mission_id: string;
  name: string;
  type: "isr" | "relay" | "decoy" | "ground";
  leader_asset_id: string | null;
  status: string;
}

export interface Asset {
  id: string;
  name: string;
  asset_class: "scout" | "relay" | "observer";
  team_id: string | null;
  status: string;
  autonomy_level: number;
  speed: number;
  range_m: number;
  battery_capacity: number;
}

export interface Sensor {
  id: string;
  asset_id: string;
  type: string;
  range_m: number;
  fov_deg: number;
  detection_probability: number;
}

export interface Link {
  id: string;
  from_asset_id: string;
  to_asset_id: string;
  quality: number;
  latency_ms: number;
  is_active: boolean;
}

export interface Contact {
  id: string;
  mission_id: string;
  detected_by_asset_id: string;
  position_x: number;
  position_y: number;
  confidence: number;
  type: string;
  last_seen_at: number;
}

export interface ThreatZone {
  id: string;
  mission_id: string;
  type: "exclusion" | "signal_degradation";
  center_x: number;
  center_y: number;
  radius_m: number;
  intensity: number;
  active: boolean;
}

export interface Event {
  id: string;
  mission_id: string;
  topic: string;
  event_type: string;
  entity_id: string;
  payload: Record<string, unknown>;
  timestamp: number;
}

export interface Assignment {
  id: string;
  asset_id: string;
  team_id: string;
  objective_id: string | null;
  task_type: string;
  status: string;
  assigned_at: number;
}

export interface Explanation {
  id: string;
  entity_id: string;
  entity_type: string;
  what: string;
  why: string;
  what_changed: string;
  what_next: string;
  confidence: number;
  created_at: number;
}

export interface ReplayFrame {
  id: string;
  mission_id: string;
  tick: number;
  state_snapshot: Record<string, unknown>;
  timestamp: number;
}
