/** Optional sign, digits, and one decimal separator (comma or dot). No grouping. */
export const DECIMAL_INPUT_STRING = /^-?\d+([.,]\d+)?$/;

/** Same as DECIMAL_INPUT_STRING but at most two fraction digits (paper thickness). */
export const DECIMAL_INPUT_STRING_MAX2_FRAC = /^-?\d+([.,]\d{1,2})?$/;

export function trimDecimalInput(value) {
  return String(value ?? "").trim();
}

export function isValidDecimalInput(value) {
  const raw = trimDecimalInput(value);
  return raw !== "" && DECIMAL_INPUT_STRING.test(raw);
}

export function isValidDecimalInputMax2Frac(value) {
  const raw = trimDecimalInput(value);
  return raw !== "" && DECIMAL_INPUT_STRING_MAX2_FRAC.test(raw);
}

export function normalizeDecimalInputForApi(value) {
  const raw = trimDecimalInput(value);
  if (!isValidDecimalInput(raw)) {
    return raw;
  }
  return raw.replace(",", ".");
}