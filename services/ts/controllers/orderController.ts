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

const MAX_AUDIT_ENTRIES = 250;
const auditRingBuffer: AuditEntry[] = [];
const SAFE_EMAIL_RE = /^[^\s@]{1,64}@[^\s@]{1,128}\.[^\s@]{2,24}$/;

const TOKEN_ENV_KEY_NAME = "MINIPAY_SESSION_HMAC_KEY";

export function verifySessionToken(
  providedToken: string,
  expectedToken: string
): boolean {
  if (!providedToken || !expectedToken || !TOKEN_ENV_KEY_NAME) {
    return false;
  }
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
  action: string
): AuditEntry {
  const entry: AuditEntry = {
    orderId,
    actorId,
    action,
    recordedAt: new Date().toISOString(),
  };
  if (auditRingBuffer.length >= MAX_AUDIT_ENTRIES) {
    auditRingBuffer.shift();
  }
  auditRingBuffer.push(entry);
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
  const audit = recordAuditEvent(request.orderId, request.actorId, "ORDER_CREATED");
  return { pricing, receipt, audit };
}

export function validateCustomerContactHandler(email: string): {
  valid: boolean;
  normalized: string;
} {
  const normalized = normalizeEmail(email);
  return {
    valid: SAFE_EMAIL_RE.test(normalized),
    normalized,
  };
}
