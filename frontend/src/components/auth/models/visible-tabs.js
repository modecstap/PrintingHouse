const SALES_MANAGER_HIDDEN_TAB_IDS = new Set([
  "references-equipment",
  "references-staff",
  "references-materials",
  "reference-values",
]);

/**
 * @template {{ id: string }} T
 * @param {readonly T[]} tabs
 * @param {{ isAuthenticated: boolean, role: string | undefined }} session
 * @returns {T[]}
 */
export function visibleTabs(tabs, { isAuthenticated, role }) {
  if (!isAuthenticated) {
    return [...tabs];
  }
  if (role === "engineer") {
    return [...tabs];
  }
  if (role === "sales-manager") {
    return tabs.filter((tab) => !SALES_MANAGER_HIDDEN_TAB_IDS.has(tab.id));
  }
  return tabs.filter((tab) => tab.id === "auth");
}