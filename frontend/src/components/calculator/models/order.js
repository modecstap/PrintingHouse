import {
  DECIMAL_STRING,
  isCoercibleIdField,
  isCoercibleIntegerField,
  isCoercibleMoneyField,
  isNonEmptyStringField,
  isPositiveIntegerField,
} from "./form-coerce";
import { isLaminationActive, isManualEdgesBlock } from "./form";

export {
  applyBindingTypeChange,
  emptyAdditionalWork,
  emptyBinding,
  emptyBlock,
  emptyCalculatorForm,
  emptyDieCutOperation,
  emptyFilmFields,
  emptyLaminateOperation,
  emptyPaperFields,
  filmOptionFromCatalog,
  isLaminationActive,
  isManualEdgesBlock,
  paperFromSheet,
  sheetFormatFromSheet,
} from "./form";

export {
  applyBlockCatalogDefaults,
  applyCatalogDefaultsToForm,
  applyFilmsCatalogToForm,
  applyOperationCatalogDefaults,
  applySheetsCatalogToForm,
} from "./apply-catalogs";

export { toCalculatorForm } from "./order-form";
export { toOrderWrite } from "./order-write";

function blockLabelPrefix(blockCount, index) {
  return blockCount > 1 ? `Блок ${index + 1}: ` : "";
}

function additionalWorkLabelPrefix(workCount, index) {
  return workCount > 1 ? `Доп. работа ${index + 1}: ` : "Доп. работа: ";
}

function pushWhenInvalid(missing, isValid, label) {
  if (!isValid) {
    missing.push(label);
  }
}

function collectPrintMissingLabels(print, blockPrefix, missing) {
  const labelPrefix = blockPrefix ? `${blockPrefix}Печать: ` : "Печать: ";
  pushWhenInvalid(
    missing,
    isCoercibleIdField(print.printerId),
    `${labelPrefix}Принтер`,
  );
  pushWhenInvalid(
    missing,
    isCoercibleIdField(print.operatorId),
    `${labelPrefix}Печатник`,
  );
}

function collectLaminateMissingLabels(laminate, block, blockPrefix, missing) {
  if (!isLaminationActive(block.lamination)) {
    return;
  }
  const labelPrefix = blockPrefix ? `${blockPrefix}Ламинация: ` : "Ламинация: ";
  pushWhenInvalid(
    missing,
    isCoercibleIdField(laminate.laminatorId),
    `${labelPrefix}Ламинатор`,
  );
  pushWhenInvalid(
    missing,
    isCoercibleIdField(laminate.operatorId),
    `${labelPrefix}Оператор`,
  );
}

function collectCutMissingLabels(cut, blockPrefix, missing) {
  const cutterOk = isCoercibleIdField(cut.cutterId);
  const operatorOk = isCoercibleIdField(cut.operatorId);
  if (cutterOk && operatorOk) {
    return;
  }
  if (!cutterOk && !operatorOk) {
    return;
  }
  const labelPrefix = blockPrefix ? `${blockPrefix}Рез: ` : "Рез: ";
  pushWhenInvalid(missing, cutterOk, `${labelPrefix}Резак`);
  pushWhenInvalid(missing, operatorOk, `${labelPrefix}Оператор`);
}

function collectDieCutMissingLabels(dieCutOperation, block, blockPrefix, missing) {
  if (!block.dieCut) {
    return;
  }
  const labelPrefix = blockPrefix ? `${blockPrefix}Высечка: ` : "Высечка: ";
  pushWhenInvalid(
    missing,
    isCoercibleIdField(dieCutOperation.operatorId),
    `${labelPrefix}Оператор`,
  );
}

function collectBlockMissingLabels(block, blockCount, blockIndex, missing) {
  const prefix = blockLabelPrefix(blockCount, blockIndex);
  pushWhenInvalid(
    missing,
    isPositiveIntegerField(block.count),
    `${prefix}Листов`,
  );
  pushWhenInvalid(
    missing,
    isPositiveIntegerField(block.target.width),
    `${prefix}Ширина`,
  );
  pushWhenInvalid(
    missing,
    isPositiveIntegerField(block.target.height),
    `${prefix}Высота`,
  );
  pushWhenInvalid(
    missing,
    isNonEmptyStringField(block.paperType),
    `${prefix}Тип`,
  );
  pushWhenInvalid(
    missing,
    isCoercibleIntegerField(block.paperDensity),
    `${prefix}Плотность`,
  );
  pushWhenInvalid(
    missing,
    isCoercibleIdField(block.paperSheetId),
    `${prefix}Печатный лист`,
  );
  const chromaCatalogSelected =
    !block.chromaManual &&
    typeof block.chromaCatalogId === "string" &&
    block.chromaCatalogId.trim() !== "";
  const chromaFilled =
    chromaCatalogSelected ||
    (isCoercibleIntegerField(block.cyan) &&
      isCoercibleIntegerField(block.magenta) &&
      isCoercibleIntegerField(block.yellow) &&
      isCoercibleIntegerField(block.black));
  pushWhenInvalid(missing, chromaFilled, `${prefix}Цветность`);
  if (isLaminationActive(block.lamination)) {
    pushWhenInvalid(
      missing,
      isCoercibleIdField(block.filmId),
      `${prefix}Плёнка`,
    );
  }
  if (isManualEdgesBlock(block)) {
    pushWhenInvalid(
      missing,
      isCoercibleIntegerField(block.bleeds),
      `${prefix}Вылеты`,
    );
    pushWhenInvalid(
      missing,
      isCoercibleIntegerField(block.spacing),
      `${prefix}Поля`,
    );
  }
  collectPrintMissingLabels(block.print, prefix, missing);
  collectLaminateMissingLabels(block.laminate, block, prefix, missing);
  collectCutMissingLabels(block.cut, prefix, missing);
  collectDieCutMissingLabels(block.dieCutOperation, block, prefix, missing);
}

function collectAdditionalWorkMissingLabels(work, workCount, workIndex, missing) {
  const prefix = additionalWorkLabelPrefix(workCount, workIndex);
  pushWhenInvalid(
    missing,
    String(work.name ?? "").trim() !== "",
    `${prefix}Работа`,
  );
  pushWhenInvalid(
    missing,
    isCoercibleMoneyField(work.price),
    `${prefix}Стоимость`,
  );
  pushWhenInvalid(
    missing,
    isCoercibleIntegerField(work.markup),
    `${prefix}Наценка`,
  );
}

function collectBindingMissingLabels(binding, missing) {
  const type = String(binding?.type ?? "").trim();
  if (!type) {
    return;
  }
  pushWhenInvalid(
    missing,
    isNonEmptyStringField(binding.side),
    "Переплёт: Сторона",
  );
  if (type === "STAPLE") {
    pushWhenInvalid(
      missing,
      isCoercibleIdField(binding.stapleId),
      "Переплёт: Скоба",
    );
    pushWhenInvalid(
      missing,
      isCoercibleIdField(binding.stapleBinderId),
      "Переплёт: Станок",
    );
    pushWhenInvalid(
      missing,
      isCoercibleIdField(binding.stapleOperatorId),
      "Переплёт: Оператор",
    );
    pushWhenInvalid(
      missing,
      isPositiveIntegerField(binding.stapleCount),
      "Переплёт: Количество скоб",
    );
    return;
  }
  if (type === "GLUE") {
    pushWhenInvalid(
      missing,
      isCoercibleIdField(binding.glueId),
      "Переплёт: Клей",
    );
    pushWhenInvalid(
      missing,
      isCoercibleIdField(binding.glueBinderId),
      "Переплёт: Станок",
    );
    pushWhenInvalid(
      missing,
      isCoercibleIdField(binding.glueOperatorId),
      "Переплёт: Оператор",
    );
    return;
  }
  if (type === "SPIRAL") {
    pushWhenInvalid(
      missing,
      isCoercibleIdField(binding.springId),
      "Переплёт: Пружина",
    );
    pushWhenInvalid(
      missing,
      isCoercibleIdField(binding.spiralBinderId),
      "Переплёт: Станок",
    );
    pushWhenInvalid(
      missing,
      isCoercibleIdField(binding.spiralOperatorId),
      "Переплёт: Оператор",
    );
    return;
  }
  if (type === "HARDCOVER") {
    pushWhenInvalid(
      missing,
      isCoercibleMoneyField(binding.salary),
      "Переплёт: Зарплата",
    );
  }
}

export function calculatorFormMissingFieldLabels(form) {
  const missing = [];
  if (!form?.blocks?.length) {
    missing.push("Блок");
    return missing;
  }
  pushWhenInvalid(missing, isPositiveIntegerField(form.count), "Тираж");
  collectBindingMissingLabels(form.binding, missing);
  pushWhenInvalid(missing, isCoercibleIntegerField(form.partsMarkup), "Наценка");
  form.blocks.forEach((block, index) => {
    collectBlockMissingLabels(block, form.blocks.length, index, missing);
  });
  const works = form.additionalWorks ?? [];
  works.forEach((work, index) => {
    collectAdditionalWorkMissingLabels(work, works.length, index, missing);
  });
  return missing;
}

export function isCalculatorFormReadyForQuote(form) {
  return calculatorFormMissingFieldLabels(form).length === 0;
}

function requireDecimalString(raw, field) {
  if (typeof raw !== "string" || !DECIMAL_STRING.test(raw)) {
    throw new Error(`order report: ${field} must be a decimal string`);
  }
  return raw;
}

export function toOrderReport(raw) {
  return {
    product_price: requireDecimalString(raw?.product_price, "product_price"),
    order_price: requireDecimalString(raw?.order_price, "order_price"),
    income: requireDecimalString(raw?.income, "income"),
    impositions: (() => {
      if (!Array.isArray(raw?.impositions)) {
        throw new Error("order report: impositions must be an array");
      }
      return raw.impositions.map((value, index) => {
        if (typeof value !== "number" || !Number.isInteger(value)) {
          throw new Error(`order report: impositions[${index}] must be an integer`);
        }
        return value;
      });
    })(),
  };
}

export function formatOrderCreatedDate(isoString) {
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) {
    throw new Error("order: created_at is not a valid date");
  }
  return date.toLocaleDateString("ru-RU");
}

export function toOrderSummary(raw) {
  if (typeof raw?.id !== "number") {
    throw new Error("order: id must be a number");
  }
  if (typeof raw?.count !== "number") {
    throw new Error("order: count must be a number");
  }
  if (typeof raw?.created_at !== "string" || raw.created_at.trim() === "") {
    throw new Error("order: created_at must be a non-empty string");
  }
  return {
    id: raw.id,
    count: raw.count,
    description: String(raw.description ?? ""),
    created_at: raw.created_at,
  };
}
