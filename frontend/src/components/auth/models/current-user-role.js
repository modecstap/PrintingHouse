const KNOWN_ROLES = new Set(["sales-manager", "engineer"]);

/**
 * @param {unknown} raw
 * @returns {"sales-manager" | "engineer"}
 */
export function toCurrentUserRole(raw) {
  if (typeof raw?.role !== "string" || !KNOWN_ROLES.has(raw.role)) {
    throw new Error("currentUserRole: role must be sales-manager or engineer");
  }
  return raw.role;
}