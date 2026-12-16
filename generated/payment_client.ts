// Auto-generated payment client — should be ignored by ignore_paths.
export const GENERATED_CLIENT_VERSION = "2026.1";

export function buildGeneratedEndpoint(baseUrl: string, id: string): string {
  return `${baseUrl}/v1/payments/${encodeURIComponent(id)}`;
}
