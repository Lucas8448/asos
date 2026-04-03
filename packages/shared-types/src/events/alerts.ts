import { z } from "zod";

export const AlertEventSchema = z.object({
  event_type: z.literal("alert"),
  alert_id: z.string(),
  severity: z.enum(["info", "warning", "critical"]),
  type: z.string(),
  message: z.string(),
  entity_id: z.string(),
  timestamp: z.number(),
});

export type AlertEvent = z.infer<typeof AlertEventSchema>;
