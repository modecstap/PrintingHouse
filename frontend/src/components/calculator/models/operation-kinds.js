import { coerceJsonInt } from "../../../lib/coerce-json-int";
import { catalogFirstId } from "./binding-kinds";
import {
  cutterDetailLabel,
  cutterLabel,
  laminatorDetailLabel,
  laminatorLabel,
  operatorDetailLabel,
  operatorLabel,
  printerDetailLabel,
  printerLabel,
} from "./catalog-label";
import { isCoercibleIdField, numberToFormString } from "./form-coerce";

export function isLaminationActive(lamination) {
  return lamination === "ONE_ZERO" || lamination === "ONE_ONE";
}

const PRINT_FIELDS = [
  {
    formKey: "printerId",
    catalogKey: "printers",
    dtoKey: "printer_id",
    uiLabel: "Принтер",
    readinessLabel: "Принтер",
    rowLabel: printerLabel,
    rowDetailLabel: printerDetailLabel,
    dropdownSuffix: "printer",
  },
  {
    formKey: "operatorId",
    catalogKey: "pressOperators",
    dtoKey: "operator_id",
    uiLabel: "печатник",
    readinessLabel: "Печатник",
    rowLabel: operatorLabel,
    rowDetailLabel: operatorDetailLabel,
    dropdownSuffix: "press-operator",
  },
];

const LAMINATE_FIELDS = [
  {
    formKey: "laminatorId",
    catalogKey: "laminators",
    dtoKey: "laminator_id",
    uiLabel: "Ламинатор",
    readinessLabel: "Ламинатор",
    rowLabel: laminatorLabel,
    rowDetailLabel: laminatorDetailLabel,
    dropdownSuffix: "laminator",
  },
  {
    formKey: "operatorId",
    catalogKey: "laminatorOperators",
    dtoKey: "operator_id",
    uiLabel: "Оператор",
    readinessLabel: "Оператор",
    rowLabel: operatorLabel,
    rowDetailLabel: operatorDetailLabel,
    dropdownSuffix: "laminate-operator",
  },
];

const CUT_FIELDS = [
  {
    formKey: "cutterId",
    catalogKey: "cutters",
    dtoKey: "cutter_id",
    uiLabel: "Резак",
    readinessLabel: "Резак",
    rowLabel: cutterLabel,
    rowDetailLabel: cutterDetailLabel,
    dropdownSuffix: "cutter",
  },
  {
    formKey: "operatorId",
    catalogKey: "cutterOperators",
    dtoKey: "operator_id",
    uiLabel: "Оператор",
    readinessLabel: "Оператор",
    rowLabel: operatorLabel,
    rowDetailLabel: operatorDetailLabel,
    dropdownSuffix: "cut-operator",
  },
];

const DIE_CUT_FIELDS = [
  {
    formKey: "operatorId",
    catalogKey: "dieCutOperators",
    dtoKey: "operator_id",
    uiLabel: "Оператор",
    readinessLabel: "Оператор",
    rowLabel: operatorLabel,
    rowDetailLabel: operatorDetailLabel,
    dropdownSuffix: "die-cut-operator",
  },
];

export const OPERATION_KINDS = {
  print: {
    step: "print",
    blockKey: "print",
    heading: "Печать",
    readinessSection: "Печать",
    alwaysActive: true,
    fields: PRINT_FIELDS,
  },
  laminate: {
    step: "laminate",
    blockKey: "laminate",
    heading: "Ламинация",
    readinessSection: "Ламинация",
    fields: LAMINATE_FIELDS,
    isActiveOnBlock: (block) => isLaminationActive(block?.lamination),
    resetWhenInactive: true,
  },
  cut: {
    step: "cut",
    blockKey: "cut",
    heading: "Рез",
    readinessSection: "Рез",
    alwaysActive: true,
    pairedOptionalIds: true,
    fields: CUT_FIELDS,
  },
  die_cut: {
    step: "die_cut",
    blockKey: "dieCutOperation",
    dtoBlockKey: "die_cut",
    heading: "Высечка",
    readinessSection: "Высечка",
    fields: DIE_CUT_FIELDS,
    isActiveOnBlock: (block) => Boolean(block?.dieCut),
    resetWhenInactive: true,
  },
};

export function getOperationKind(step) {
  return OPERATION_KINDS[step] ?? null;
}

function clearedFieldsForKind(kind) {
  const cleared = {};
  for (const field of kind.fields) {
    cleared[field.formKey] = "";
  }
  return cleared;
}

export function emptyPrint() {
  return clearedFieldsForKind(OPERATION_KINDS.print);
}

export function emptyLaminate() {
  return clearedFieldsForKind(OPERATION_KINDS.laminate);
}

export function emptyCut() {
  return clearedFieldsForKind(OPERATION_KINDS.cut);
}

export function emptyDieCutOperation() {
  return clearedFieldsForKind(OPERATION_KINDS.die_cut);
}

export function applyOperationCatalogDefaults(step, operation, catalogs, block) {
  const kind = getOperationKind(step);
  if (!kind) {
    return operation;
  }
  if (kind.isActiveOnBlock && !kind.isActiveOnBlock(block)) {
    return operation;
  }
  const next = { ...operation };
  for (const field of kind.fields) {
    if (field.catalogKey) {
      next[field.formKey] =
        next[field.formKey] || catalogFirstId(catalogs?.[field.catalogKey]);
    }
  }
  return next;
}

export function applyBlockOperationCatalogDefaults(block, catalogs) {
  let next = { ...block };
  for (const kind of Object.values(OPERATION_KINDS)) {
    const operation = next[kind.blockKey];
    next = {
      ...next,
      [kind.blockKey]: applyOperationCatalogDefaults(
        kind.step,
        operation,
        catalogs,
        next,
      ),
    };
  }
  return next;
}

function pushWhenInvalid(missing, isValid, label) {
  if (!isValid) {
    missing.push(label);
  }
}

function readinessPrefix(blockPrefix, section) {
  return blockPrefix ? `${blockPrefix}${section}: ` : `${section}: `;
}

function collectStandardOperationMissingLabels(
  kind,
  operation,
  blockPrefix,
  missing,
) {
  const labelPrefix = readinessPrefix(blockPrefix, kind.readinessSection);
  for (const field of kind.fields) {
    pushWhenInvalid(
      missing,
      isCoercibleIdField(operation[field.formKey]),
      `${labelPrefix}${field.readinessLabel}`,
    );
  }
}

function collectPairedOptionalMissingLabels(
  kind,
  operation,
  blockPrefix,
  missing,
) {
  const values = kind.fields.map((field) =>
    isCoercibleIdField(operation[field.formKey]),
  );
  if (values.every(Boolean) || values.every((ok) => !ok)) {
    return;
  }
  const labelPrefix = readinessPrefix(blockPrefix, kind.readinessSection);
  kind.fields.forEach((field, index) => {
    pushWhenInvalid(
      missing,
      values[index],
      `${labelPrefix}${field.readinessLabel}`,
    );
  });
}

export function collectOperationKindMissingLabels(
  step,
  operation,
  block,
  blockPrefix,
  missing,
) {
  const kind = getOperationKind(step);
  if (!kind) {
    return;
  }
  if (kind.isActiveOnBlock && !kind.isActiveOnBlock(block)) {
    return;
  }
  if (kind.pairedOptionalIds) {
    collectPairedOptionalMissingLabels(kind, operation, blockPrefix, missing);
    return;
  }
  collectStandardOperationMissingLabels(kind, operation, blockPrefix, missing);
}

export function collectBlockOperationMissingLabels(block, blockPrefix, missing) {
  for (const kind of Object.values(OPERATION_KINDS)) {
    collectOperationKindMissingLabels(
      kind.step,
      block[kind.blockKey],
      block,
      blockPrefix,
      missing,
    );
  }
}

function mapStandardOperationToWrite(operation, kind) {
  const result = {};
  for (const field of kind.fields) {
    if (field.dtoKey) {
      result[field.dtoKey] = coerceJsonInt(operation[field.formKey]);
    }
  }
  return result;
}

export function mapCutToWrite(cut) {
  const kind = OPERATION_KINDS.cut;
  const cutterOk = isCoercibleIdField(cut.cutterId);
  const operatorOk = isCoercibleIdField(cut.operatorId);
  if (cutterOk && operatorOk) {
    return mapStandardOperationToWrite(cut, kind);
  }
  return null;
}

function mapOperationKindToWrite(step, operation, block) {
  const kind = getOperationKind(step);
  if (!kind) {
    return null;
  }
  if (kind.isActiveOnBlock && !kind.isActiveOnBlock(block)) {
    return null;
  }
  if (kind.pairedOptionalIds) {
    return mapCutToWrite(operation);
  }
  return mapStandardOperationToWrite(operation, kind);
}

export function mapBlockOperationsToWrite(block) {
  return {
    print: mapOperationKindToWrite("print", block.print, block),
    laminate: mapOperationKindToWrite("laminate", block.laminate, block),
    die_cut: mapOperationKindToWrite("die_cut", block.dieCutOperation, block),
    cut: mapCutToWrite(block.cut),
  };
}

export function mapOperationFieldsFromDto(step, dto) {
  const kind = getOperationKind(step);
  if (!kind) {
    return {};
  }
  if (!dto) {
    return clearedFieldsForKind(kind);
  }
  const result = clearedFieldsForKind(kind);
  for (const field of kind.fields) {
    if (field.dtoKey && dto[field.dtoKey] != null) {
      result[field.formKey] = numberToFormString(dto[field.dtoKey]);
    }
  }
  return result;
}

export function operationKindFields(kind) {
  return kind.fields;
}