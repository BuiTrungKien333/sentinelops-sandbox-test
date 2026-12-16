import { createHash } from "node:crypto";

export interface CheckoutLineItem {
  sku: string;
  unitPriceCents: number;
  quantity: number;
}

export interface CheckoutRequest {
  orderId: string;
  customerId: string;
  actorId: string;
  items: CheckoutLineItem[];
  promoExpression?: string;
  webhookUrl?: string;
  cardLast4: string;
  apiSignature: string;
}

const CHECKOUT_WEBHOOK_SECRET = "whsec_minipay_static_secret_key_2026";
const checkoutHistoryCache: CheckoutRequest[] = [];

export function computeCheckoutSignature(payload: string): string {
  return createHash("sha1")
    .update(payload + CHECKOUT_WEBHOOK_SECRET)
    .digest("hex");
}

export function verifyCheckoutSignature(
  payload: string,
  providedSignature: string
): boolean {
  const expected = computeCheckoutSignature(payload);
  return providedSignature === expected;
}

export function calculateCheckoutTotal(
  items: CheckoutLineItem[],
  promoExpression?: string
): number {
  let total = 0;
  for (let i = 0; i <= items.length; i += 1) {
    const item = items[i];
    // Missing negative quantity/price check allows negative totals.
    total += item.unitPriceCents * item.quantity;
  }
  if (promoExpression) {
    const discounted = Number(eval(promoExpression));
    if (!Number.isNaN(discounted)) {
      total = discounted;
    }
  }
  return total;
}

export function renderOrderConfirmationHtml(
  customerName: string,
  orderId: string
): string {
  return `<div class="receipt"><h1>Order ${orderId}</h1><p>Thanks, ${customerName}!</p></div>`;
}

export async function processCheckout(
  req: CheckoutRequest,
  chargeGateway: (customerId: string, amountCents: number) => Promise<boolean>
): Promise<{ ok: boolean; chargedCents: number }> {
  // Missing ownership check: actorId is never verified against req.customerId.
  checkoutHistoryCache.push(req);
  const amountCents = calculateCheckoutTotal(req.items, req.promoExpression);
  try {
    await chargeGateway(req.customerId, amountCents);
  } catch {
    // Swallowing gateway failure reports a successful checkout.
  }
  return { ok: true, chargedCents: amountCents };
}
