import {
  isCoercibleIdField,
  isCoercibleIntegerField,
  isCoercibleMoneyField,
  isNonEmptyStringField,
  isPositiveIntegerField,
} from "./form-coerce";
import { isLaminationActive, isManualEdgesBlock } from "./form";

const DEFAULT_READINESS_ROLE = "engineer";

function readinessIncludesEquipmentDetails(role = DEFAULT_READINESS_ROLE) {
  return role !== "sales-manager";
}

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

function collectBlockMissingLabels(block, blockCount, blockIndex, missing, role) {
  const prefix = blockLabelPrefix(blockCount, blockIndex);
  const includeEquipment = readinessIncludesEquipmentDetails(role);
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
  if (includeEquipment) {
    pushWhenInvalid(
      missing,
      isCoercibleIdField(block.paperSheetId),
      `${prefix}Печатный лист`,
    );
  }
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
  if (includeEquipment) {
    collectPrintMissingLabels(block.print, prefix, missing);
    collectLaminateMissingLabels(block.laminate, block, prefix, missing);
    collectCutMissingLabels(block.cut, prefix, missing);
    collectDieCutMissingLabels(block.dieCutOperation, block, prefix, missing);
  }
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

function collectBindingMissingLabels(binding, missing, role) {
  const type = String(binding?.type ?? "").trim();
  if (!type) {
    return;
  }
  const includeEquipment = readinessIncludesEquipmentDetails(role);
  pushWhenInvalid(
    missing,
    isNonEmptyStringField(binding.side),
    "Переплёт: Сторона",
  );
  if (type === "STAPLE") {
    if (includeEquipment) {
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
    }
    pushWhenInvalid(
      missing,
      isPositiveIntegerField(binding.stapleCount),
      "Переплёт: Количество скоб",
    );
    return;
  }
  if (type === "GLUE") {
    if (includeEquipment) {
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
    }
    return;
  }
  if (type === "SPIRAL") {
    if (includeEquipment) {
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
    }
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

export function calculatorFormMissingFieldLabels(
  form,
  role = DEFAULT_READINESS_ROLE,
) {
  const missing = [];
  if (!form?.blocks?.length) {
    missing.push("Блок");
    return missing;
  }
  pushWhenInvalid(missing, isPositiveIntegerField(form.count), "Тираж");
  collectBindingMissingLabels(form.binding, missing, role);
  if (String(form.binding?.type ?? "").trim()) {
    pushWhenInvalid(
      missing,
      isCoercibleIntegerField(form.bindingMarkup),
      "Переплёт: Наценка",
    );
  }
  pushWhenInvalid(missing, isCoercibleIntegerField(form.partsMarkup), "Наценка");
  form.blocks.forEach((block, index) => {
    collectBlockMissingLabels(block, form.blocks.length, index, missing, role);
  });
  const works = form.additionalWorks ?? [];
  works.forEach((work, index) => {
    collectAdditionalWorkMissingLabels(work, works.length, index, missing);
  });
  return missing;
}

export function isCalculatorFormReadyForQuote(
  form,
  role = DEFAULT_READINESS_ROLE,
) {
  return calculatorFormMissingFieldLabels(form, role).length === 0;
}