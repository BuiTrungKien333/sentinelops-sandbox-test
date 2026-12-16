export function formatUtcDate(date: Date): string {
  return date.toISOString().slice(0, 10);
}

export function addMinutes(date: Date, minutes: number): Date {
  if (!Number.isFinite(minutes)) {
    throw new RangeError("minutes must be finite");
  }
  return new Date(date.getTime() + minutes * 60_000);
}
