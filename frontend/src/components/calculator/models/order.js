function newClientKey() {
  return crypto.randomUUID();
}

function coerceIntegerField(value) {
  const raw = typeof value === "string" ? value.trim() : String(value ?? "");
  if (raw === "") {
    return "";
  }
  if (/^-?\d+$/.test(raw)) {
    return Number(raw);
  }
  return raw;
}

function coerceMoneyField(value) {
  return String(value ?? "").trim();
}

function coerceIdField(value) {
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

function numberToFormString(value) {
  return String(value);
}

function emptyPrintOperation() {
  return {
    clientKey: newClientKey(),
    kind: "print",
    printerId: "",
    operatorId: "",
  };
}

function emptyLaminateOperation() {
  return {
    clientKey: newClientKey(),
    kind: "laminate",
    laminatorId: "",
    operatorId: "",
  };
}

function emptyCutOperation() {
  return {
    clientKey: newClientKey(),
    kind: "cut",
    cutterId: "",
    operatorId: "",
  };
}

function emptyDieCutOperation() {
  return {
    clientKey: newClientKey(),
    kind: "die_cut",
    operatorId: "",
  };
}

const BLOCK_OPERATION_KIND_ORDER = ["print", "laminate", "cut", "die_cut"];

export function sortBlockOperationsByKind(operations) {
  return [...operations].sort(
    (a, b) =>
      BLOCK_OPERATION_KIND_ORDER.indexOf(a.kind) -
      BLOCK_OPERATION_KIND_ORDER.indexOf(b.kind),
  );
}

export function isLaminationActive(lamination) {
  return lamination === "ONE_ZERO" || lamination === "ONE_ONE";
}

function ensureMandatoryBlockOperations(operations) {
  const next = [...operations];
  if (!next.some((op) => op.kind === "print")) {
    next.push(emptyPrintOperation());
  }
  if (!next.some((op) => op.kind === "laminate")) {
    next.push(emptyLaminateOperation());
  }
  if (!next.some((op) => op.kind === "cut")) {
    next.push(emptyCutOperation());
  }
  if (!next.some((op) => op.kind === "die_cut")) {
    next.push(emptyDieCutOperation());
  }
  return sortBlockOperationsByKind(next);
}

export function emptyBlock() {
  return {
    clientKey: newClientKey(),
    count: "0",
    target: { name: "", width: "0", height: "0" },
    paperType: "",
    paperDensity: "",
    paperSheetId: "",
    paper: {
      name: "",
      density: "",
      thickness: "",
      price_per_kilo: "0",
    },
    sheetFormat: { name: "", width: "0", height: "0" },
    chromaId: "",
    chromaName: "",
    chromaManual: false,
    cyan: "",
    magenta: "",
    yellow: "",
    black: "",
    lamination: "DONT",
    filmId: "",
    film: { name: "", price: "0", density: "0" },
    dieCut: false,
    edgesId: "",
    edgesName: "",
    edgesManual: false,
    bleeds: "0",
    spacing: "0",
    operations: [
      emptyPrintOperation(),
      emptyLaminateOperation(),
      emptyCutOperation(),
      emptyDieCutOperation(),
    ],
  };
}

export function emptyAdditionalWork() {
  return {
    clientKey: newClientKey(),
    name: "",
    price: "0",
    description: "",
    markup: "0",
  };
}

export function emptyCalculatorForm() {
  return {
    count: "0",
    description: "",
    partsMarkup: "0",
    blocks: [emptyBlock()],
    additionalWorks: [],
  };
}

function mapPressSheetToWrite(block) {
  return {
    id: coerceIdField(block.paperSheetId),
    paper: {
      name: String(block.paper?.name ?? ""),
      density: coerceIntegerField(block.paper?.density),
      thickness: coerceMoneyField(block.paper?.thickness),
      price_per_kilo: coerceMoneyField(block.paper?.price_per_kilo),
    },
    format: {
      name: String(block.sheetFormat?.name ?? ""),
      width: coerceIntegerField(block.sheetFormat?.width),
      height: coerceIntegerField(block.sheetFormat?.height),
    },
  };
}

function mapChromaToWrite(block) {
  return {
    id: coerceIdField(block.chromaId) || 0,
    name: String(block.chromaName ?? ""),
    cyan: coerceIntegerField(block.cyan),
    magenta: coerceIntegerField(block.magenta),
    yellow: coerceIntegerField(block.yellow),
    black: coerceIntegerField(block.black),
  };
}

function cutIdsToWrite(operation) {
  return {
    cutter_id: isCoercibleIdField(operation.cutterId)
      ? coerceIdField(operation.cutterId)
      : null,
    operator_id: isCoercibleIdField(operation.operatorId)
      ? coerceIdField(operation.operatorId)
      : null,
  };
}

function mapOperationToWrite(operation, block) {
  if (operation.kind === "print") {
    return {
      kind: "print",
      printer_id: coerceIdField(operation.printerId),
      operator_id: coerceIdField(operation.operatorId),
    };
  }
  if (operation.kind === "laminate") {
    return {
      kind: "laminate",
      laminator_id: coerceIdField(operation.laminatorId),
      operator_id: coerceIdField(operation.operatorId),
    };
  }
  if (operation.kind === "cut") {
    return { kind: "cut", ...cutIdsToWrite(operation) };
  }
  if (operation.kind === "die_cut") {
    return {
      kind: "die_cut",
      operator_id: coerceIdField(operation.operatorId),
    };
  }
  throw new Error(`order: unknown operation kind ${operation.kind}`);
}

function includeOperationInWrite(operation, block) {
  if (operation.kind === "laminate") {
    return isLaminationActive(block.lamination);
  }
  if (operation.kind === "die_cut") {
    return Boolean(block.dieCut);
  }
  if (operation.kind === "cut") {
    const ids = cutIdsToWrite(operation);
    return ids.cutter_id != null || ids.operator_id != null;
  }
  return true;
}

function mapBlockToWrite(block) {
  const lamination = block.lamination || "DONT";
  return {
    specification: {
      target: {
        name: "",
        width: coerceIntegerField(block.target.width),
        height: coerceIntegerField(block.target.height),
      },
      paper_type: String(block.paperType ?? ""),
      paper_density: coerceIntegerField(block.paperDensity),
      chroma: mapChromaToWrite(block),
      lamination,
      film_id: isLaminationActive(lamination)
        ? coerceIdField(block.filmId)
        : null,
      die_cut: Boolean(block.dieCut),
      edges: {
        id: coerceIdField(block.edgesId) || 0,
        name: String(block.edgesName ?? ""),
        bleeds: coerceIntegerField(block.bleeds),
        spacing: coerceIntegerField(block.spacing),
      },
    },
    count: coerceIntegerField(block.count),
    press_sheet: mapPressSheetToWrite(block),
    operations: block.operations
      .filter((operation) => includeOperationInWrite(operation, block))
      .map((operation) => mapOperationToWrite(operation, block)),
  };
}

export function toOrderWrite(form) {
  return {
    count: coerceIntegerField(form.count),
    description: String(form.description ?? ""),
    product: {
      parts_markup: coerceIntegerField(form.partsMarkup),
      blocks: form.blocks.map(mapBlockToWrite),
      operations: form.additionalWorks.map((work) => ({
        name: work.name,
        price: coerceMoneyField(work.price),
        description: work.description,
        markup: coerceIntegerField(work.markup),
      })),
    },
  };
}

function mapOperationFromDto(operation) {
  if (operation.kind === "print") {
    return {
      clientKey: newClientKey(),
      kind: "print",
      printerId: numberToFormString(operation.printer_id),
      operatorId: numberToFormString(operation.operator_id),
    };
  }
  if (operation.kind === "laminate") {
    return {
      clientKey: newClientKey(),
      kind: "laminate",
      laminatorId: numberToFormString(operation.laminator_id),
      operatorId: numberToFormString(operation.operator_id),
    };
  }
  if (operation.kind === "cut") {
    return {
      clientKey: newClientKey(),
      kind: "cut",
      cutterId: numberToFormString(operation.cutter_id),
      operatorId: numberToFormString(operation.operator_id),
    };
  }
  if (operation.kind === "die_cut") {
    return {
      clientKey: newClientKey(),
      kind: "die_cut",
      operatorId: numberToFormString(operation.operator_id),
    };
  }
  throw new Error(`order: unknown operation kind ${operation.kind}`);
}

export function emptyPaperFields() {
  return {
    name: "",
    density: "",
    thickness: "",
    price_per_kilo: "0",
  };
}

export function paperFromSheet(sheet) {
  return {
    name: sheet.paper.name,
    density: String(sheet.paper.density),
    thickness: String(sheet.paper.thickness),
    price_per_kilo: sheet.paper.price_per_kilo,
  };
}

export function sheetFormatFromSheet(sheet) {
  if (!sheet.format) {
    return { name: "", width: "0", height: "0" };
  }
  return {
    name: sheet.format.name,
    width: String(sheet.format.width),
    height: String(sheet.format.height),
  };
}

export function emptyFilmFields() {
  return { name: "", price: "0", density: "0" };
}

export function filmOptionFromCatalog(film) {
  return {
    name: film.name,
    price: film.price,
    density: String(film.density),
  };
}

function applyFilmCatalogToBlock(block, films) {
  if (!block.filmId) {
    return block;
  }
  const film = films.find((row) => String(row.id) === String(block.filmId));
  if (!film) {
    return block;
  }
  return {
    ...block,
    film: filmOptionFromCatalog(film),
  };
}

export function applySheetsCatalogToForm(form, sheets) {
  return {
    ...form,
    blocks: form.blocks.map((block) => {
      if (!block.paperSheetId) {
        return block;
      }
      const sheet = sheets.find(
        (row) => String(row.id) === String(block.paperSheetId),
      );
      if (!sheet) {
        return block;
      }
      return {
        ...block,
        paper: paperFromSheet(sheet),
        sheetFormat: sheetFormatFromSheet(sheet),
      };
    }),
  };
}

export function applyFilmsCatalogToForm(form, films) {
  return {
    ...form,
    blocks: form.blocks.map((block) => applyFilmCatalogToBlock(block, films)),
  };
}

function catalogFirstId(items) {
  return items?.length > 0 ? String(items[0].id) : "";
}

export function applyOperationCatalogDefaults(operation, catalogs, block) {
  if (operation.kind === "print") {
    return {
      ...operation,
      printerId: operation.printerId || catalogFirstId(catalogs.printers),
      operatorId:
        operation.operatorId || catalogFirstId(catalogs.pressOperators),
    };
  }
  if (operation.kind === "laminate") {
    if (!isLaminationActive(block?.lamination)) {
      return operation;
    }
    return {
      ...operation,
      laminatorId:
        operation.laminatorId || catalogFirstId(catalogs.laminators),
      operatorId:
        operation.operatorId || catalogFirstId(catalogs.laminatorOperators),
    };
  }
  if (operation.kind === "cut") {
    return {
      ...operation,
      cutterId: operation.cutterId || catalogFirstId(catalogs.cutters),
      operatorId:
        operation.operatorId || catalogFirstId(catalogs.cutterOperators),
    };
  }
  if (operation.kind === "die_cut") {
    if (!block?.dieCut) {
      return operation;
    }
    return {
      ...operation,
      operatorId:
        operation.operatorId || catalogFirstId(catalogs.dieCutOperators),
    };
  }
  return operation;
}

function blockFieldsFromEdgesRow(row) {
  return {
    edgesId: String(row.id),
    edgesName: row.name,
    bleeds: String(row.bleeds),
    spacing: String(row.spacing),
  };
}

export function isManualEdgesBlock(block) {
  return Boolean(block.edgesManual);
}

function chromaFieldsFromRow(row) {
  return {
    chromaId: String(row.id),
    chromaName: row.name,
    chromaManual: false,
    cyan: String(row.cyan),
    magenta: String(row.magenta),
    yellow: String(row.yellow),
    black: String(row.black),
  };
}

function applyChromaCatalogDefaults(block, catalogs) {
  const rows = catalogs.chroma ?? [];
  if (rows.length === 0) {
    return {
      ...block,
      chromaManual: true,
      chromaId: "",
    };
  }
  if (block.chromaManual) {
    return {
      ...block,
      chromaId: "",
      chromaName: String(block.chromaName ?? ""),
    };
  }
  const selected = rows.find((row) => String(row.id) === block.chromaId);
  if (selected) {
    return {
      ...block,
      ...chromaFieldsFromRow(selected),
    };
  }
  if (block.chromaId === "" || block.chromaId === undefined) {
    return {
      ...block,
      ...chromaFieldsFromRow(rows[0]),
    };
  }
  return {
    ...block,
    chromaManual: true,
    chromaId: "",
  };
}

function applyEdgesCatalogDefaults(block, catalogs) {
  const rows = catalogs.edges ?? [];
  if (rows.length === 0) {
    return {
      ...block,
      edgesId: "",
      edgesName: "",
      edgesManual: true,
    };
  }
  if (block.edgesManual) {
    return {
      ...block,
      edgesId: "",
      edgesName: String(block.edgesName ?? ""),
    };
  }
  const selected = rows.find((row) => String(row.id) === block.edgesId);
  if (selected) {
    return {
      ...block,
      edgesManual: false,
      ...blockFieldsFromEdgesRow(selected),
    };
  }
  return {
    ...block,
    edgesManual: false,
    ...blockFieldsFromEdgesRow(rows[0]),
  };
}

export function applyBlockCatalogDefaults(block, catalogs) {
  let next = applyEdgesCatalogDefaults({ ...block }, catalogs);
  next = applyChromaCatalogDefaults(next, catalogs);
  if (isLaminationActive(next.lamination)) {
    next = {
      ...next,
      filmId: next.filmId || catalogFirstId(catalogs.films),
    };
  }
  return {
    ...next,
    operations: ensureMandatoryBlockOperations(next.operations).map((operation) =>
      applyOperationCatalogDefaults(operation, catalogs, next),
    ),
  };
}

export function applyCatalogDefaultsToForm(form, catalogs) {
  return {
    ...form,
    blocks: form.blocks.map((block) =>
      applyBlockCatalogDefaults(block, catalogs),
    ),
  };
}

function mapChromaFromDto(chroma) {
  const catalogChroma = chroma?.id != null && Number(chroma.id) > 0;
  return {
    chromaManual: !catalogChroma,
    chromaId: catalogChroma ? numberToFormString(chroma.id) : "",
    chromaName: chroma?.name ?? "",
    cyan: chroma?.cyan != null ? numberToFormString(chroma.cyan) : "",
    magenta:
      chroma?.magenta != null ? numberToFormString(chroma.magenta) : "",
    yellow: chroma?.yellow != null ? numberToFormString(chroma.yellow) : "",
    black: chroma?.black != null ? numberToFormString(chroma.black) : "",
  };
}

function mapBlockFromDto(block) {
  const specification = block.specification;
  const pressSheet = block.press_sheet;
  const edges = specification.edges;
  return {
    clientKey: newClientKey(),
    count: numberToFormString(block.count),
    target: {
      name: specification.target.name,
      width: numberToFormString(specification.target.width),
      height: numberToFormString(specification.target.height),
    },
    paperType: specification.paper_type ?? "",
    paperDensity:
      specification.paper_density != null
        ? numberToFormString(specification.paper_density)
        : "",
    paperSheetId:
      pressSheet?.id != null ? numberToFormString(pressSheet.id) : "",
    paper: pressSheet?.paper
      ? paperFromSheet(pressSheet)
      : {
          name: "",
          density: "",
          thickness: "",
          price_per_kilo: "0",
        },
    sheetFormat: pressSheet
      ? sheetFormatFromSheet(pressSheet)
      : { name: "", width: "0", height: "0" },
    ...mapChromaFromDto(specification.chroma),
    lamination: specification.lamination ?? "DONT",
    filmId:
      specification.film_id != null
        ? numberToFormString(specification.film_id)
        : "",
    film: { name: "", price: "0", density: "0" },
    dieCut: Boolean(specification.die_cut),
    edgesManual: !(edges?.id != null && Number(edges.id) > 0),
    edgesId:
      edges?.id != null && Number(edges.id) > 0
        ? numberToFormString(edges.id)
        : "",
    edgesName: edges?.name ?? "",
    bleeds: numberToFormString(edges?.bleeds ?? 0),
    spacing: numberToFormString(edges?.spacing ?? 0),
    operations: ensureMandatoryBlockOperations(
      (block.operations ?? []).map(mapOperationFromDto),
    ),
  };
}

export function toCalculatorForm(order) {
  const blocks = order.product?.blocks;
  if (!Array.isArray(blocks) || blocks.length === 0) {
    throw new Error("order: product.blocks must not be empty");
  }
  return {
    count: numberToFormString(order.count),
    description: order.description ?? "",
    partsMarkup: numberToFormString(order.product.parts_markup),
    blocks: blocks.map(mapBlockFromDto),
    additionalWorks: (order.product.operations ?? []).map((work) => ({
      clientKey: newClientKey(),
      name: work.name,
      price: work.price,
      description: work.description,
      markup: numberToFormString(work.markup),
    })),
  };
}

const DECIMAL_STRING = /^-?\d+(\.\d+)?$/;
const SIGNED_INT_STRING = /^-?\d+$/;

function isCoercibleIntegerField(value) {
  const raw =
    typeof value === "string" ? value.trim() : String(value ?? "").trim();
  return raw !== "" && SIGNED_INT_STRING.test(raw);
}

function isCoercibleIdField(value) {
  if (value === "" || value === undefined || value === null) {
    return false;
  }
  const raw = String(value).trim();
  return raw !== "" && SIGNED_INT_STRING.test(raw);
}

function isNonEmptyStringField(value) {
  return String(value ?? "").trim() !== "";
}

function isCoercibleMoneyField(value) {
  const raw = String(value ?? "").trim();
  return raw !== "" && DECIMAL_STRING.test(raw);
}

function isPositiveIntegerField(value) {
  if (!isCoercibleIntegerField(value)) {
    return false;
  }
  return Number(String(value).trim()) > 0;
}

const OPERATION_KIND_LABEL = {
  print: "Печать",
  laminate: "Ламинация",
  cut: "Рез",
  die_cut: "Высечка",
};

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

function collectOperationMissingLabels(operation, block, blockPrefix, missing) {
  const kindLabel = OPERATION_KIND_LABEL[operation.kind] ?? operation.kind;
  const labelPrefix = blockPrefix ? `${blockPrefix}${kindLabel}: ` : `${kindLabel}: `;

  if (operation.kind === "print") {
    pushWhenInvalid(
      missing,
      isCoercibleIdField(operation.printerId),
      `${labelPrefix}Принтер`,
    );
    pushWhenInvalid(
      missing,
      isCoercibleIdField(operation.operatorId),
      `${labelPrefix}Печатник`,
    );
    return;
  }
  if (operation.kind === "laminate") {
    if (!isLaminationActive(block.lamination)) {
      return;
    }
    pushWhenInvalid(
      missing,
      isCoercibleIdField(operation.laminatorId),
      `${labelPrefix}Ламинатор`,
    );
    pushWhenInvalid(
      missing,
      isCoercibleIdField(operation.operatorId),
      `${labelPrefix}Оператор`,
    );
    return;
  }
  if (operation.kind === "cut") {
    return;
  }
  if (operation.kind === "die_cut") {
    if (!block.dieCut) {
      return;
    }
    pushWhenInvalid(
      missing,
      isCoercibleIdField(operation.operatorId),
      `${labelPrefix}Оператор`,
    );
  }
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
  const chromaFilled =
    (!block.chromaManual && isCoercibleIdField(block.chromaId)) ||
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
  for (const operation of block.operations) {
    collectOperationMissingLabels(operation, block, prefix, missing);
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

export function calculatorFormMissingFieldLabels(form) {
  const missing = [];
  if (!form?.blocks?.length) {
    missing.push("Блок");
    return missing;
  }
  pushWhenInvalid(missing, isPositiveIntegerField(form.count), "Тираж");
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

export {
  emptyPrintOperation,
  emptyLaminateOperation,
  emptyCutOperation,
  emptyDieCutOperation,
};
