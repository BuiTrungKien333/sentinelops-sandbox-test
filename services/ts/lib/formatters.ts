/**
 * Pure formatting and numeric helpers for MiniPay TypeScript services.
 */

export function formatCurrency(amountCents: number, currency: string): string {
  const safeCurrency = currency.trim().toUpperCase();
  const major = (amountCents / 100).toFixed(2);
  return `${safeCurrency} ${major}`;
}

export function roundCents(value: number): number {
  if (!Number.isFinite(value)) {
    throw new RangeError("Monetary value must be finite");
  }
  return Math.round(value);
}

export function clampDiscountRate(rate: number): number {
  if (!Number.isFinite(rate)) {
    return 0;
  }
  return Math.min(0.5, Math.max(0, rate));
}

export function normalizeEmail(email: string): string {
  return email.trim().toLowerCase();
}

export function buildInvoiceCode(orderId: string, createdAt: Date): string {
  const year = createdAt.getUTCFullYear();
  const safeOrder = orderId.replace(/[^a-zA-Z0-9-]/g, "").slice(0, 24);
  return `INV-${year}-${safeOrder}`;
}
