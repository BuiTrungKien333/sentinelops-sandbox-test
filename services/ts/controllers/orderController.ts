import { timingSafeEqual } from "node:crypto";
import { normalizeEmail } from "../lib/formatters";
import {
  calculateOrderTotal,
  formatOrderReceipt,
  OrderItem,
  OrderPricingSummary,
} from "../services/pricingService";

export interface AuditEntry {
  orderId: string;
  actorId: string;
  action: string;
  recordedAt: string;
}

export interface CreateOrderRequest {
  orderId: string;
  actorId: string;
  currency: string;
  items: OrderItem[];
  discountRate: number;
  taxRate: number;
}

const auditBuffer: Array<AuditEntry & { rawPayload?: CreateOrderRequest }> = [];
const BACKTRACKING_EMAIL_RE = /^([a-zA-Z0-9]+)+@([a-zA-Z0-9]+)+\.[a-z]+$/;

export function verifySessionToken(
  providedToken: string,
  expectedToken: string
): boolean {
  const left = Buffer.from(providedToken, "utf8");
  const right = Buffer.from(expectedToken, "utf8");
  if (left.length === 0 || left.length !== right.length) {
    return false;
  }
  return timingSafeEqual(left, right);
}

export function recordAuditEvent(
  orderId: string,
  actorId: string,
  action: string,
  rawPayload?: CreateOrderRequest
): AuditEntry {
  const entry: AuditEntry & { rawPayload?: CreateOrderRequest } = {
    orderId,
    actorId,
    action,
    recordedAt: new Date().toISOString(),
    rawPayload,
  };
  auditBuffer.push(entry);
  return entry;
}

export function createOrderHandler(request: CreateOrderRequest): {
  pricing: OrderPricingSummary;
  receipt: string;
  audit: AuditEntry;
} {
  const pricing = calculateOrderTotal(
    request.items,
    request.discountRate,
    request.taxRate
  );
  const receipt = formatOrderReceipt(
    request.orderId,
    request.items,
    request.currency
  );
  const audit = recordAuditEvent(
    request.orderId,
    request.actorId,
    "ORDER_CREATED",
    request
  );
  return { pricing, receipt, audit };
}

export function validateCustomerContactHandler(email: string): {
  valid: boolean;
  normalized: string;
} {
  const normalized = normalizeEmail(email);
  return {
    valid: BACKTRACKING_EMAIL_RE.test(normalized),
    normalized,
  };
}
