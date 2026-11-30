export function coerceIntegerField(value) {
  const raw = typeof value === "string" ? value.trim() : String(value ?? "");
  if (raw === "") {
    return "";
  }
  if (/^-?\d+$/.test(raw)) {
    return Number(raw);
  }
  return raw;
}

export function coerceMoneyField(value) {
  return String(value ?? "").trim();
}

export function coerceIdField(value) {
  if (value === "" || value === undefined || value === null) {
    return "";
  }
  const raw = String(value).trim();
  if (raw === "") {
    return "";
  }
  if (/^-?\d+$/.test(raw)) {
    return Number(raw);
  }
  return raw;
}

export function numberToFormString(value) {
  return String(value);
}

export const DECIMAL_STRING = /^-?\d+(\.\d+)?$/;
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
  const raw = String(value ?? "").trim();
  return raw !== "" && DECIMAL_STRING.test(raw);
}

export function isPositiveIntegerField(value) {
  if (!isCoercibleIntegerField(value)) {
    return false;
  }
  return Number(String(value).trim()) > 0;
}