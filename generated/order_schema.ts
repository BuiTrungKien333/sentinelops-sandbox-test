// Auto-generated TypeScript schema — should be ignored by ignore_paths.
export interface GeneratedOrderRecord {
  orderId: string;
  amountCents: number;
  currency: string;
}

export function serializeGeneratedOrder(record: GeneratedOrderRecord): string {
  return JSON.stringify(record);
}
