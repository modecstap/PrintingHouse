import { isValidDecimalInput, normalizeDecimalInputForApi } from "../../../lib/parse-decimal-input";

export function coerceMoneyField(value) {
  return normalizeDecimalInputForApi(value);
}

export function numberToFormString(value) {
  return String(value);
}

export { DECIMAL_INPUT_STRING as DECIMAL_STRING } from "../../../lib/parse-decimal-input";
export const SIGNED_INT_STRING = /^-?\d+$/;

export function isCoercibleIntegerField(value) {
  const raw =
    typeof value === "string" ? value.trim() : String(value ?? "").trim();
  return raw !== "" && SIGNED_INT_STRING.test(raw);
}

export function isCoercibleIdField(value) {
  if (value === "" || value === undefined || value === null) {
    return false;
  }
  const raw = String(value).trim();
  return raw !== "" && SIGNED_INT_STRING.test(raw);
}

export function isNonEmptyStringField(value) {
  return String(value ?? "").trim() !== "";
}

export function isCoercibleMoneyField(value) {
  return isValidDecimalInput(value);
}

export function isPositiveIntegerField(value) {
  if (!isCoercibleIntegerField(value)) {
    return false;
  }
  return Number(String(value).trim()) > 0;
}