import { coerceJsonInt } from "../../../lib/coerce-json-int";
import {
  coerceMoneyField,
  isCoercibleIdField,
  isCoercibleMoneyField,
  isPositiveIntegerField,
  numberToFormString,
} from "./form-coerce";
import { springLabel, springShortLabel } from "./catalog-label";

export function catalogFirstId(items) {
  return items?.length > 0 ? String(items[0].id) : "";
}

const namedRowLabel = (row) => row.name;

const STAPLE_FIELDS = [
  {
    formKey: "stapleId",
    catalogKey: "staples",
    dtoKey: "staple_id",
    readinessLabel: "Переплёт: Скоба",
    equipmentOnly: true,
    writeKind: "id",
    uiType: "catalog",
    uiLabel: "Скоба",
    rowLabel: namedRowLabel,
    rowDetailLabel: namedRowLabel,
    dropdownId: "calculator-binding-staple",
  },
  {
    formKey: "stapleBinderId",
    catalogKey: "stapleBinders",
    dtoKey: "staple_binder_id",
    readinessLabel: "Переплёт: Станок",
    equipmentOnly: true,
    writeKind: "id",
    uiType: "catalog",
    uiLabel: "Станок",
    rowLabel: namedRowLabel,
    rowDetailLabel: namedRowLabel,
    dropdownId: "calculator-binding-staple-binder",
  },
  {
    formKey: "stapleOperatorId",
    catalogKey: "stapleOperators",
    dtoKey: "staple_operator_id",
    readinessLabel: "Переплёт: Оператор",
    equipmentOnly: true,
    writeKind: "id",
    uiType: "catalog",
    uiLabel: "Оператор",
    rowLabel: namedRowLabel,
    rowDetailLabel: namedRowLabel,
    dropdownId: "calculator-binding-staple-operator",
  },
  {
    formKey: "stapleCount",
    dtoKey: "staple_count",
    readinessLabel: "Переплёт: Количество скоб",
    equipmentOnly: false,
    writeKind: "integer",
    uiType: "number",
    uiLabel: "Скоб",
    numberFieldId: "calculator-binding-staple-count",
  },
];

const GLUE_FIELDS = [
  {
    formKey: "glueId",
    catalogKey: "glues",
    dtoKey: "glue_id",
    readinessLabel: "Переплёт: Клей",
    equipmentOnly: true,
    writeKind: "id",
    uiType: "catalog",
    uiLabel: "Клей",
    rowLabel: namedRowLabel,
    rowDetailLabel: namedRowLabel,
    dropdownId: "calculator-binding-glue",
  },
  {
    formKey: "glueBinderId",
    catalogKey: "glueBinders",
    dtoKey: "glue_binder_id",
    readinessLabel: "Переплёт: Станок",
    equipmentOnly: true,
    writeKind: "id",
    uiType: "catalog",
    uiLabel: "Станок",
    rowLabel: namedRowLabel,
    rowDetailLabel: namedRowLabel,
    dropdownId: "calculator-binding-glue-binder",
  },
  {
    formKey: "glueOperatorId",
    catalogKey: "glueOperators",
    dtoKey: "glue_operator_id",
    readinessLabel: "Переплёт: Оператор",
    equipmentOnly: true,
    writeKind: "id",
    uiType: "catalog",
    uiLabel: "Оператор",
    rowLabel: namedRowLabel,
    rowDetailLabel: namedRowLabel,
    dropdownId: "calculator-binding-glue-operator",
  },
];

const SPIRAL_FIELDS = [
  {
    formKey: "springId",
    catalogKey: "springs",
    dtoKey: "spring_id",
    readinessLabel: "Переплёт: Пружина",
    equipmentOnly: true,
    writeKind: "id",
    uiType: "catalog",
    uiLabel: "Пружина",
    rowLabel: springShortLabel,
    rowDetailLabel: springLabel,
    dropdownId: "calculator-binding-spring",
  },
  {
    formKey: "spiralBinderId",
    catalogKey: "spiralBinders",
    dtoKey: "spiral_binder_id",
    readinessLabel: "Переплёт: Станок",
    equipmentOnly: true,
    writeKind: "id",
    uiType: "catalog",
    uiLabel: "Станок",
    rowLabel: namedRowLabel,
    rowDetailLabel: namedRowLabel,
    dropdownId: "calculator-binding-spiral-binder",
  },
  {
    formKey: "spiralOperatorId",
    catalogKey: "spiralOperators",
    dtoKey: "spiral_operator_id",
    readinessLabel: "Переплёт: Оператор",
    equipmentOnly: true,
    writeKind: "id",
    uiType: "catalog",
    uiLabel: "Оператор",
    rowLabel: namedRowLabel,
    rowDetailLabel: namedRowLabel,
    dropdownId: "calculator-binding-spiral-operator",
  },
  {
    formKey: "springCount",
    dtoKey: "spring_count",
    readinessLabel: "Переплёт: Количество пружин",
    equipmentOnly: false,
    writeKind: "integer",
    uiType: "number",
    uiLabel: "Пружин",
    numberFieldId: "calculator-binding-spiral-count",
  },
];

const HARDCOVER_FIELDS = [
  {
    formKey: "salary",
    dtoKey: "salary",
    readinessLabel: "Переплёт: Зарплата",
    equipmentOnly: false,
    writeKind: "money",
    readKind: "money",
    uiType: "money",
    uiLabel: "Зарплата",
    textFieldId: "calculator-binding-salary",
  },
];

export const BINDING_KINDS = {
  STAPLE: { type: "STAPLE", label: "Скоба", fields: STAPLE_FIELDS },
  GLUE: { type: "GLUE", label: "Клей", fields: GLUE_FIELDS },
  SPIRAL: { type: "SPIRAL", label: "Пружина", fields: SPIRAL_FIELDS },
  HARDCOVER: {
    type: "HARDCOVER",
    label: "Твёрдый",
    fields: HARDCOVER_FIELDS,
    hideEquipmentPanel: true,
  },
};

export const BINDING_TYPE_OPTIONS = Object.values(BINDING_KINDS).map(
  ({ type, label }) => ({ value: type, label }),
);

const ALL_TYPE_FIELDS = Object.values(BINDING_KINDS).flatMap(
  (kind) => kind.fields,
);

export function getBindingKind(type) {
  const key = String(type ?? "").trim();
  return BINDING_KINDS[key] ?? null;
}

export function clearedBindingTypeFields() {
  const cleared = {};
  for (const field of ALL_TYPE_FIELDS) {
    cleared[field.formKey] = "";
  }
  return cleared;
}

export function bindingDefaultsForType(type, catalogs) {
  const cleared = clearedBindingTypeFields();
  const kind = getBindingKind(type);
  if (!kind) {
    return cleared;
  }
  const next = { ...cleared };
  for (const field of kind.fields) {
    if (field.catalogKey) {
      next[field.formKey] = catalogFirstId(catalogs?.[field.catalogKey]);
    }
  }
  return next;
}

export function emptyBinding() {
  return {
    type: "",
    side: "",
    ...clearedBindingTypeFields(),
  };
}

export function applyBindingTypeChange(binding, nextType, catalogs) {
  if (!nextType || nextType === "") {
    return emptyBinding();
  }
  const side = binding?.side ?? "";
  return {
    type: nextType,
    side,
    ...bindingDefaultsForType(nextType, catalogs),
  };
}

export function applyBindingCatalogDefaults(binding, catalogs) {
  const base = binding ?? emptyBinding();
  const kind = getBindingKind(base.type);
  if (!kind) {
    return base;
  }
  let next = { ...base };
  for (const field of kind.fields) {
    if (field.catalogKey) {
      next[field.formKey] =
        next[field.formKey] || catalogFirstId(catalogs?.[field.catalogKey]);
    }
  }
  return next;
}

function fieldWriteValue(binding, field) {
  const raw = binding[field.formKey];
  if (field.writeKind === "money") {
    return coerceMoneyField(raw);
  }
  return coerceJsonInt(raw);
}

function fieldReadinessValid(binding, field) {
  const raw = binding[field.formKey];
  if (field.writeKind === "money") {
    return isCoercibleMoneyField(raw);
  }
  if (field.writeKind === "integer") {
    return isPositiveIntegerField(raw);
  }
  return isCoercibleIdField(raw);
}

function pushWhenInvalid(missing, isValid, label) {
  if (!isValid) {
    missing.push(label);
  }
}

export function collectBindingKindMissingLabels(
  binding,
  missing,
  includeEquipment,
) {
  const type = String(binding?.type ?? "").trim();
  if (!type) {
    return;
  }
  const kind = getBindingKind(type);
  if (!kind) {
    return;
  }
  for (const field of kind.fields) {
    if (field.equipmentOnly && !includeEquipment) {
      if (field.writeKind === "integer") {
        pushWhenInvalid(
          missing,
          fieldReadinessValid(binding, field),
          field.readinessLabel,
        );
      }
      continue;
    }
    pushWhenInvalid(
      missing,
      fieldReadinessValid(binding, field),
      field.readinessLabel,
    );
  }
}

export function mapBindingKindToWrite(binding) {
  const type = String(binding?.type ?? "").trim();
  if (!type) {
    return null;
  }
  const kind = getBindingKind(type);
  const side = String(binding.side ?? "");
  const result = { type, side };
  if (!kind) {
    return result;
  }
  for (const field of kind.fields) {
    if (field.dtoKey) {
      result[field.dtoKey] = fieldWriteValue(binding, field);
    }
  }
  return result;
}

export function mapBindingFieldsFromDto(bindingDto) {
  if (!bindingDto) {
    return emptyBinding();
  }
  const type = String(bindingDto.type ?? "");
  const base = {
    type,
    side: String(bindingDto.side ?? ""),
    ...clearedBindingTypeFields(),
  };
  const kind = getBindingKind(type);
  if (!kind) {
    return base;
  }
  for (const field of kind.fields) {
    if (field.dtoKey && bindingDto[field.dtoKey] != null) {
      if (field.readKind === "money") {
        base[field.formKey] = String(bindingDto[field.dtoKey]);
      } else {
        base[field.formKey] = numberToFormString(bindingDto[field.dtoKey]);
      }
    }
  }
  return base;
}

export function bindingKindPublicFields(kind) {
  return kind.fields.filter((field) => !field.equipmentOnly);
}

export function bindingKindEquipmentFields(kind) {
  return kind.fields.filter(
    (field) => field.equipmentOnly && field.uiType === "catalog",
  );
}