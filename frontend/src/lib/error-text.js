export function errorText(error, fallback) {
  return error instanceof Error ? error.message : fallback;
}