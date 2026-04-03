import { z } from "zod";

export const WaypointSchema = z.object({
  x: z.number(),
  y: z.number(),
});

export const SectorSchema = z.object({
  x1: z.number(),
  y1: z.number(),
  x2: z.number(),
  y2: z.number(),
});

export const MissionCreatedEventSchema = z.object({
  event_type: z.literal("mission_created"),
  entity_id: z.string(),
  mission_id: z.string(),
  name: z.string(),
  seed: z.number(),
  timestamp: z.number(),
});

export type MissionCreatedEvent = z.infer<typeof MissionCreatedEventSchema>;

export const TeamAssignedEventSchema = z.object({
  event_type: z.literal("team_assigned"),
  entity_id: z.string(),
  team_id: z.string(),
  mission_id: z.string(),
  sector: SectorSchema,
  role: z.string(),
  asset_ids: z.array(z.string()),
  timestamp: z.number(),
});

export type TeamAssignedEvent = z.infer<typeof TeamAssignedEventSchema>;

export const AssetTaskedEventSchema = z.object({
  event_type: z.literal("asset_tasked"),
  entity_id: z.string(),
  asset_id: z.string(),
  team_id: z.string(),
  task_type: z.string(),
  waypoint: WaypointSchema,
  timestamp: z.number(),
});

export type AssetTaskedEvent = z.infer<typeof AssetTaskedEventSchema>;

export const AssetLostEventSchema = z.object({
  event_type: z.literal("asset_lost"),
  entity_id: z.string(),
  asset_id: z.string(),
  reason: z.string(),
  last_position: WaypointSchema,
  timestamp: z.number(),
});

export type AssetLostEvent = z.infer<typeof AssetLostEventSchema>;

export const ObjectiveCompletedEventSchema = z.object({
  event_type: z.literal("objective_completed"),
  entity_id: z.string(),
  objective_id: z.string(),
  mission_id: z.string(),
  completed_by: z.array(z.string()),
  timestamp: z.number(),
});

export type ObjectiveCompletedEvent = z.infer<typeof ObjectiveCompletedEventSchema>;

export const ReplanTriggeredEventSchema = z.object({
  event_type: z.literal("replan_triggered"),
  entity_id: z.string(),
  team_id: z.string(),
  reason: z.string(),
  priority: z.enum(["high", "medium", "low"]),
  timestamp: z.number(),
});

export type ReplanTriggeredEvent = z.infer<typeof ReplanTriggeredEventSchema>;

export const DomainTopicEventSchema = z.discriminatedUnion("event_type", [
  MissionCreatedEventSchema,
  TeamAssignedEventSchema,
  AssetTaskedEventSchema,
  AssetLostEventSchema,
  ObjectiveCompletedEventSchema,
  ReplanTriggeredEventSchema,
]);

export type DomainTopicEvent = z.infer<typeof DomainTopicEventSchema>;
