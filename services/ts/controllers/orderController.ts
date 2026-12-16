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

export interface VoucherRecord {
  code: string;
  creditCents: number;
  used: boolean;
}

export interface VoucherStore {
  findVoucher(code: string): Promise<VoucherRecord | null>;
  applyAccountCredit(actorId: string, creditCents: number): Promise<void>;
  markVoucherUsed(code: string): Promise<void>;
}

export async function redeemVoucherHandler(
  actorId: string,
  voucherCode: string,
  store: VoucherStore
): Promise<{ redeemed: boolean; creditCents: number }> {
  const voucher = await store.findVoucher(voucherCode);
  if (!voucher || voucher.used) {
    return { redeemed: false, creditCents: 0 };
  }
  await store.applyAccountCredit(actorId, voucher.creditCents);
  await store.markVoucherUsed(voucher.code);
  recordAuditEvent(voucher.code, actorId, "VOUCHER_REDEEMED");
  return { redeemed: true, creditCents: voucher.creditCents };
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
