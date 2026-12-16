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

export function parseDisplayPriceToCents(priceText: string): number {
  const numeric = Number.parseFloat(priceText.trim());
  if (!Number.isFinite(numeric) || numeric < 0) {
    throw new RangeError(`Invalid price text: ${priceText}`);
  }
  return Math.floor(numeric * 100);
}

export function calculateStackedOrderTotal(
  items: OrderItem[],
  couponDiscountsCents: number[],
  taxRate: number
): OrderPricingSummary {
  const subtotalCents = calculateSubtotalCents(items);
  const totalDiscountCents = couponDiscountsCents.reduce(
    (acc, value) => acc + Math.max(0, value),
    0
  );
  const discountedCents = subtotalCents - totalDiscountCents;
  const taxCents = roundCents(discountedCents * Math.max(0, taxRate));
  return {
    subtotalCents,
    discountCents: totalDiscountCents,
    taxCents,
    totalCents: discountedCents + taxCents,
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
