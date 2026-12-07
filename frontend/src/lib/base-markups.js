export const FALLBACK_BASE_MARKUPS = {
  parts_markup: 80,
  binding_markup: 80,
  additional_work_markup: 80,
};

function requireInteger(raw, field) {
  if (typeof raw?.[field] !== "number" || !Number.isInteger(raw[field])) {
    throw new Error(`base markups: ${field} must be an integer`);
  }
  return raw[field];
}

export function toBaseMarkups(raw) {
  return {
    parts_markup: requireInteger(raw, "parts_markup"),
    binding_markup: requireInteger(raw, "binding_markup"),
    additional_work_markup: requireInteger(raw, "additional_work_markup"),
  };
}

export function baseMarkupsToFormStrings(dto) {
  return {
    partsMarkup: String(dto.parts_markup),
    bindingMarkup: String(dto.binding_markup),
    additionalWorkMarkup: String(dto.additional_work_markup),
  };
}