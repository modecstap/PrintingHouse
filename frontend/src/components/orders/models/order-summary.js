export function formatOrderCreatedDate(isoString) {
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) {
    throw new Error("order: created_at is not a valid date");
  }
  return date.toLocaleDateString("ru-RU");
}

export function toOrderSummary(raw) {
  if (typeof raw?.id !== "number") {
    throw new Error("order: id must be a number");
  }
  if (typeof raw?.count !== "number") {
    throw new Error("order: count must be a number");
  }
  if (typeof raw?.created_at !== "string" || raw.created_at.trim() === "") {
    throw new Error("order: created_at must be a non-empty string");
  }
  return {
    id: raw.id,
    count: raw.count,
    description: String(raw.description ?? ""),
    created_at: raw.created_at,
  };
}