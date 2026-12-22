const KNOWN_ROLES = new Set(["sales-manager", "engineer", "unassigned"]);

/**
 * @param {unknown} raw
 * @returns {"sales-manager" | "engineer" | "unassigned"}
 */
export function toCurrentUserRole(raw) {
  if (typeof raw?.role !== "string" || !KNOWN_ROLES.has(raw.role)) {
    throw new Error(
      "currentUserRole: role must be sales-manager, engineer, or unassigned",
    );
  }
  return raw.role;
}