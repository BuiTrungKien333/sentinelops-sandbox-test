export function chunkItems<T>(items: readonly T[], size: number): T[][] {
  if (size <= 0) {
    throw new RangeError("Chunk size must be positive");
  }
  const chunks: T[][] = [];
  for (let i = 0; i < items.length; i += size) {
    chunks.push(items.slice(i, i + size));
  }
  return chunks;
}

export function uniqueStrings(values: readonly string[]): string[] {
  return Array.from(new Set(values));
}
