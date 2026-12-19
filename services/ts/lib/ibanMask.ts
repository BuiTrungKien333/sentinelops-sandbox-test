/** Pure helper to mask IBAN tails for audit logs. */
export function maskIbanTail(iban: string): string {
  const cleaned = iban.trim();
  if (cleaned.length <= 4) {
    return "****";
  }
  return `${"*".repeat(cleaned.length - 4)}${cleaned.slice(-4)}`;
}
