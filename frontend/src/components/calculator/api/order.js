import { requestJson } from "../../../lib/api";
import { toCalculatorForm } from "../models/order-form";
import { toOrderReport } from "../models/order-report";
import { toOrderWrite } from "../models/order-write";

export async function fetchOrderForm(id, signal) {
  const data = await requestJson(`/api/orders/${id}`, { signal });
  return toCalculatorForm(data);
}

export async function quoteOrder(form, signal, sheets) {
  const raw = await requestJson("/api/orders/quote", {
    method: "POST",
    body: toOrderWrite(form, sheets),
    signal,
  });
  return toOrderReport(raw);
}

export function requireSavedOrderId(raw, action) {
  if (typeof raw?.id !== "number") {
    throw new Error(`order ${action}: id must be a number`);
  }
  return raw.id;
}

export async function saveOrder(form, sheets) {
  const raw = await requestJson("/api/orders", {
    method: "POST",
    body: toOrderWrite(form, sheets),
  });
  return requireSavedOrderId(raw, "save");
}

export async function replaceOrder(orderId, form, sheets) {
  const raw = await requestJson(`/api/orders/${orderId}`, {
    method: "PUT",
    body: toOrderWrite(form, sheets),
  });
  return requireSavedOrderId(raw, "replace");
}
