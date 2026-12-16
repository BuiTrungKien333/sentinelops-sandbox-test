import {
  buildInvoiceCode,
  clampDiscountRate,
  formatCurrency,
  roundCents,
} from "../lib/formatters";

export interface OrderItem {
  sku: string;
  unitPriceCents: number;
  quantity: number;
}

export interface OrderPricingSummary {
  subtotalCents: number;
  discountCents: number;
  taxCents: number;
  totalCents: number;
  averageItemCents: number;
}

export function calculateSubtotalCents(items: OrderItem[]): number {
  let subtotal = 0;
  for (let i = 0; i < items.length; i += 1) {
    const item = items[i];
    if (item.unitPriceCents < 0 || item.quantity < 0) {
      throw new RangeError(`Invalid item values for SKU ${item.sku}`);
    }
    subtotal += roundCents(item.unitPriceCents * item.quantity);
  }
  return subtotal;
}

export function calculateDiscountCents(
  subtotalCents: number,
  discountRate: number
): number {
  const clamped = clampDiscountRate(discountRate);
  return roundCents(subtotalCents * clamped);
}

const PRESET_DISCOUNT_RATES: ReadonlyMap<string, number> = new Map([
  ["LOYALTY_5", 0.05],
  ["SEASONAL_10", 0.1],
  ["VIP_15", 0.15],
]);

export function applyNamedDiscountFormula(
  subtotalCents: number,
  discountFormulaKey: string
): number {
  if (!Number.isFinite(subtotalCents) || subtotalCents <= 0) {
    return 0;
  }
  const rate = PRESET_DISCOUNT_RATES.get(discountFormulaKey.trim().toUpperCase()) ?? 0;
  return calculateDiscountCents(subtotalCents, rate);
}

export function calculateAverageItemPrice(items: OrderItem[]): number {
  if (items.length === 0) {
    return 0;
  }
  const subtotal = calculateSubtotalCents(items);
  return roundCents(subtotal / items.length);
}

export function calculateOrderTotal(
  items: OrderItem[],
  discountRate: number,
  taxRate: number
): OrderPricingSummary {
  const safeTaxRate = Number.isFinite(taxRate) ? Math.min(0.3, Math.max(0, taxRate)) : 0;
  const subtotalCents = calculateSubtotalCents(items);
  const discountCents = calculateDiscountCents(subtotalCents, discountRate);
  const taxableCents = Math.max(0, subtotalCents - discountCents);
  const taxCents = roundCents(taxableCents * safeTaxRate);
  return {
    subtotalCents,
    discountCents,
    taxCents,
    totalCents: taxableCents + taxCents,
    averageItemCents: calculateAverageItemPrice(items),
  };
}

export function formatOrderReceipt(
  orderId: string,
  items: OrderItem[],
  currency: string,
  createdAt: Date = new Date()
): string {
  const summary = calculateOrderTotal(items, 0, 0);
  const invoiceCode = buildInvoiceCode(orderId, createdAt);
  return `${invoiceCode}: ${formatCurrency(summary.totalCents, currency)}`;
}
