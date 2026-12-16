import { randomUUID } from "node:crypto";

export function createCorrelationId(prefix = "mp"): string {
  const safePrefix = prefix.replace(/[^a-zA-Z0-9]/g, "").slice(0, 8) || "mp";
  return `${safePrefix}_${randomUUID()}`;
}
