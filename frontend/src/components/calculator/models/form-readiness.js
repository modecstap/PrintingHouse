import {
  isCoercibleIdField,
  isCoercibleIntegerField,
  isCoercibleMoneyField,
  isNonEmptyStringField,
  isPositiveIntegerField,
} from "./form-coerce";
import { collectBindingKindMissingLabels } from "./binding-kinds";
import { isManualEdgesBlock } from "./form";
import {
  collectBlockOperationMissingLabels,
  isLaminationActive,
} from "./operation-kinds";

const DEFAULT_READINESS_ROLE = "engineer";

export function showsEquipmentDetails(role = "engineer") {
  return role !== "sales-manager";
}

function blockLabelPrefix(blockCount, index) {
  return blockCount > 1 ? `Часть ${index + 1}: ` : "";
}

function additionalWorkLabelPrefix(workCount, index) {
  return workCount > 1 ? `Доп. работа ${index + 1}: ` : "Доп. работа: ";
}

function pushWhenInvalid(missing, isValid, label) {
  if (!isValid) {
    missing.push(label);
  }
}

function collectBlockMissingLabels(block, blockCount, blockIndex, missing, role) {
  const prefix = blockLabelPrefix(blockCount, blockIndex);
  const includeEquipment = showsEquipmentDetails(role);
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
      isCoercibleIdField(block.pressSheet?.id ?? ""),
      `${prefix}Печатный лист`,
    );
  }
  const chromaCatalogSelected =
    !block.chromaManual &&
    String(block.chromaName ?? "").trim() !== "";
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
      block.filmKind === "ROLL" || block.filmKind === "PACKET",
      `${prefix}Тип плёнки`,
    );
    pushWhenInvalid(
      missing,
      String(block.filmCoating ?? "").trim() !== "",
      `${prefix}Покрытие плёнки`,
    );
    pushWhenInvalid(
      missing,
      isCoercibleIntegerField(block.filmDensity),
      `${prefix}Плотность плёнки`,
    );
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
    collectBlockOperationMissingLabels(block, prefix, missing);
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
  pushWhenInvalid(
    missing,
    isNonEmptyStringField(binding.side),
    "Переплёт: Сторона",
  );
  collectBindingKindMissingLabels(
    binding,
    missing,
    showsEquipmentDetails(role),
  );
}

export function calculatorFormMissingFieldLabels(
  form,
  role = DEFAULT_READINESS_ROLE,
) {
  const missing = [];
  if (!form?.blocks?.length) {
    missing.push("Часть");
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