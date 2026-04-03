import { z } from "zod";
import { WaypointSchema } from "./events.js";

export const AssetStateSchema = z.enum([
  "idle",
  "transit",
  "execute",
  "return_to_base",
  "lost_link",
  "emergency_land",
  "waiting",
  "shadow",
  "decoy_run",
]);

export const AssetTelemetryEventSchema = z.object({
  event_type: z.literal("asset_telemetry"),
  asset_id: z.string(),
  timestamp: z.number(),
  position: WaypointSchema,
  battery: z.number().min(0).max(1),
  comms_quality: z.number().min(0).max(1),
  state: AssetStateSchema,
  heading: z.number(),
  speed: z.number(),
  sensor_contacts: z.array(z.string()),
});

export type AssetTelemetryEvent = z.infer<typeof AssetTelemetryEventSchema>;
