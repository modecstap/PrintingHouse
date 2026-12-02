import { requestJson } from "../../../lib/api";
import { toOrderReport } from "../../calculator/models/order-report";
import { toOrderSummary } from "../models/order-summary";

export async function fetchOrderSummaries(signal) {
  const data = await requestJson("/api/orders", { signal });
  return data.map(toOrderSummary);
}

export async function fetchOrderReport(id, signal) {
  const data = await requestJson(`/api/orders/${id}/report`, { signal });
  return toOrderReport(data);
}
