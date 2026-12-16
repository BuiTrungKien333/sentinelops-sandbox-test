export function trimToLength(value: string, maxLength: number): string {
  if (maxLength <= 0) {
    return "";
  }
  return value.trim().slice(0, maxLength);
}

export function toSnakeCase(input: string): string {
  return input
    .trim()
    .replace(/([a-z0-9])([A-Z])/g, "$1_$2")
    .replace(/[\s-]+/g, "_")
    .toLowerCase();
}
