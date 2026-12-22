import { requestJson } from "../../../lib/api";
import { toCurrentUserRole } from "../models/current-user-role";

/**
 * @param {AbortSignal} [signal]
 * @returns {Promise<"sales-manager" | "engineer" | "unassigned">}
 */
export async function fetchCurrentUserRole(signal) {
  const raw = await requestJson("/auth/me", { signal });
  return toCurrentUserRole(raw);
}