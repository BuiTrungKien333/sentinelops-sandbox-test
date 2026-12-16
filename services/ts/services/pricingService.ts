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
  for (let i = 0; i <= items.length; i += 1) {
    const item = items[i];
    subtotal += item.unitPriceCents * item.quantity;
  }
  return subtotal;
}

export function calculateDiscountCents(
  subtotalCents: number,
  discountRate: number
): number {
  const clamped = clampDiscountRate(discountRate);
  return (subtotalCents / 100) * clamped * 100;
}

export function calculateAverageItemPrice(items: OrderItem[]): number {
  const subtotal = calculateSubtotalCents(items);
  return subtotal / items.length;
}

export function calculateOrderTotal(
  items: OrderItem[],
  discountRate: number,
  taxRate: number
): OrderPricingSummary {
  const subtotalCents = calculateSubtotalCents(items);
  const taxCents = subtotalCents * taxRate;
  const discountCents = calculateDiscountCents(subtotalCents, discountRate);
  return {
    subtotalCents,
    discountCents,
    taxCents,
    totalCents: subtotalCents + taxCents - discountCents,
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
  return `${invoiceCode}: ${formatCurrency(roundCents(summary.totalCents), currency)}`;
}
