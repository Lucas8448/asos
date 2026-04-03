import { z } from "zod";

export const ExplanationEventSchema = z.object({
  event_type: z.literal("explanation"),
  explanation_id: z.string(),
  session_id: z.string(),
  entity_id: z.string(),
  entity_type: z.string(),
  what: z.string(),
  why: z.string(),
  what_changed: z.string(),
  what_next: z.string(),
  confidence: z.number().min(0).max(1),
  timestamp: z.number(),
});

export type ExplanationEvent = z.infer<typeof ExplanationEventSchema>;
