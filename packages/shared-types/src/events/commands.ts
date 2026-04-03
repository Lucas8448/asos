import { z } from "zod";

// ─── Mission Command Topic (partition key: mission_id) ───────────────────────

export const MissionCommandEventSchema = z.object({
  event_type: z.literal("mission_command"),
  mission_id: z.string(),
  command: z.enum(["start", "pause", "resume", "abort"]),
  issued_by: z.string(),
  timestamp: z.number(),
});

export type MissionCommandEvent = z.infer<typeof MissionCommandEventSchema>;

export const OverrideCommandEventSchema = z.object({
  event_type: z.literal("override_command"),
  mission_id: z.string(),
  target_entity_id: z.string(),
  target_entity_type: z.string(),
  action: z.string(),
  params: z.record(z.unknown()),
  timestamp: z.number(),
});

export type OverrideCommandEvent = z.infer<typeof OverrideCommandEventSchema>;

export const ConstraintUpdateEventSchema = z.object({
  event_type: z.literal("constraint_update"),
  mission_id: z.string(),
  constraint_id: z.string(),
  constraint_type: z.string(),
  params: z.record(z.unknown()),
  timestamp: z.number(),
});

export type ConstraintUpdateEvent = z.infer<typeof ConstraintUpdateEventSchema>;

export const CommandTopicEventSchema = z.discriminatedUnion("event_type", [
  MissionCommandEventSchema,
  OverrideCommandEventSchema,
  ConstraintUpdateEventSchema,
]);

export type CommandTopicEvent = z.infer<typeof CommandTopicEventSchema>;
