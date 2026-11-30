import {
  chromaCatalogId,
  edgesCatalogId,
  formatCatalogId,
} from "../../../lib/catalog-parsers";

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

function emptyPrint() {
  return {
    printerId: "",
    operatorId: "",
  };
}

function emptyLaminate() {
  return {
    laminatorId: "",
    operatorId: "",
  };
}

function emptyCut() {
  return {
    cutterId: "",
    operatorId: "",
  };
}

function emptyDieCutOperation() {
  return {
    operatorId: "",
  };
}

export function isLaminationActive(lamination) {
  return lamination === "ONE_ZERO" || lamination === "ONE_ONE";
}

export function emptyBlock() {
  return {
    clientKey: newClientKey(),
    count: "0",
    target: { name: "", width: "0", height: "0" },
    targetFormatId: "",
    targetManual: false,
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
    chromaCatalogId: "",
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
    edgesCatalogId: "",
    edgesName: "",
    edgesManual: false,
    bleeds: "0",
    spacing: "0",
    print: emptyPrint(),
    laminate: emptyLaminate(),
    cut: emptyCut(),
    dieCutOperation: emptyDieCutOperation(),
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

export function emptyBinding() {
  return {
    type: "",
    side: "",
    stapleId: "",
    stapleOperatorId: "",
    stapleBinderId: "",
    stapleCount: "",
    glueId: "",
    glueOperatorId: "",
    glueBinderId: "",
    springId: "",
    spiralOperatorId: "",
    spiralBinderId: "",
    salary: "",
  };
}

function clearedBindingFields() {
  return {
    stapleId: "",
    stapleOperatorId: "",
    stapleBinderId: "",
    stapleCount: "",
    glueId: "",
    glueOperatorId: "",
    glueBinderId: "",
    springId: "",
    spiralOperatorId: "",
    spiralBinderId: "",
    salary: "",
  };
}

function bindingDefaultsForType(type, catalogs) {
  const cleared = clearedBindingFields();
  if (type === "STAPLE") {
    return {
      ...cleared,
      stapleId: catalogFirstId(catalogs?.staples),
      stapleOperatorId: catalogFirstId(catalogs?.stapleOperators),
      stapleBinderId: catalogFirstId(catalogs?.stapleBinders),
    };
  }
  if (type === "GLUE") {
    return {
      ...cleared,
      glueId: catalogFirstId(catalogs?.glues),
      glueOperatorId: catalogFirstId(catalogs?.glueOperators),
      glueBinderId: catalogFirstId(catalogs?.glueBinders),
    };
  }
  if (type === "SPIRAL") {
    return {
      ...cleared,
      springId: catalogFirstId(catalogs?.springs),
      spiralOperatorId: catalogFirstId(catalogs?.spiralOperators),
      spiralBinderId: catalogFirstId(catalogs?.spiralBinders),
    };
  }
  if (type === "HARDCOVER") {
    return cleared;
  }
  return cleared;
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

export function emptyCalculatorForm() {
  return {
    count: "0",
    description: "",
    partsMarkup: "0",
    binding: emptyBinding(),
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
    name: String(block.chromaName ?? ""),
    cyan: coerceIntegerField(block.cyan),
    magenta: coerceIntegerField(block.magenta),
    yellow: coerceIntegerField(block.yellow),
    black: coerceIntegerField(block.black),
  };
}

function mapCutToWrite(cut) {
  if (
    isCoercibleIdField(cut.cutterId) &&
    isCoercibleIdField(cut.operatorId)
  ) {
    return {
      cutter_id: coerceIdField(cut.cutterId),
      operator_id: coerceIdField(cut.operatorId),
    };
  }
  return null;
}

function mapBlockToWrite(block) {
  const lamination = block.lamination || "DONT";
  return {
    specification: {
      target: {
        name: block.targetManual ? "" : String(block.target.name ?? ""),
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
        name: String(block.edgesName ?? ""),
        bleeds: coerceIntegerField(block.bleeds),
        spacing: coerceIntegerField(block.spacing),
      },
    },
    count: coerceIntegerField(block.count),
    press_sheet: mapPressSheetToWrite(block),
    print: {
      printer_id: coerceIdField(block.print.printerId),
      operator_id: coerceIdField(block.print.operatorId),
    },
    laminate: isLaminationActive(lamination)
      ? {
          laminator_id: coerceIdField(block.laminate.laminatorId),
          operator_id: coerceIdField(block.laminate.operatorId),
        }
      : null,
    die_cut: block.dieCut
      ? {
          operator_id: coerceIdField(block.dieCutOperation.operatorId),
        }
      : null,
    cut: mapCutToWrite(block.cut),
  };
}

function mapBindingToWrite(binding) {
  const type = String(binding?.type ?? "").trim();
  if (!type) {
    return null;
  }
  const side = String(binding.side ?? "");
  if (type === "STAPLE") {
    return {
      type,
      side,
      staple_id: coerceIdField(binding.stapleId),
      staple_operator_id: coerceIdField(binding.stapleOperatorId),
      staple_binder_id: coerceIdField(binding.stapleBinderId),
      staple_count: coerceIntegerField(binding.stapleCount),
    };
  }
  if (type === "GLUE") {
    return {
      type,
      side,
      glue_id: coerceIdField(binding.glueId),
      glue_operator_id: coerceIdField(binding.glueOperatorId),
      glue_binder_id: coerceIdField(binding.glueBinderId),
    };
  }
  if (type === "SPIRAL") {
    return {
      type,
      side,
      spring_id: coerceIdField(binding.springId),
      spiral_operator_id: coerceIdField(binding.spiralOperatorId),
      spiral_binder_id: coerceIdField(binding.spiralBinderId),
    };
  }
  if (type === "HARDCOVER") {
    return {
      type,
      side,
      salary: coerceMoneyField(binding.salary),
    };
  }
  return { type, side };
}

export function toOrderWrite(form) {
  const product = {
    parts_markup: coerceIntegerField(form.partsMarkup),
    blocks: form.blocks.map(mapBlockToWrite),
    operations: form.additionalWorks.map((work) => ({
      name: work.name,
      price: coerceMoneyField(work.price),
      description: work.description,
      markup: coerceIntegerField(work.markup),
    })),
  };
  const binding = mapBindingToWrite(form.binding);
  if (binding) {
    product.binding = binding;
  }
  return {
    count: coerceIntegerField(form.count),
    description: String(form.description ?? ""),
    product,
  };
}

function mapPrintFromDto(printDto) {
  if (!printDto) {
    return emptyPrint();
  }
  return {
    printerId: numberToFormString(printDto.printer_id),
    operatorId: numberToFormString(printDto.operator_id),
  };
}

function mapLaminateFromDto(laminateDto) {
  if (!laminateDto) {
    return emptyLaminate();
  }
  return {
    laminatorId: numberToFormString(laminateDto.laminator_id),
    operatorId: numberToFormString(laminateDto.operator_id),
  };
}

function mapCutFromDto(cutDto) {
  if (!cutDto) {
    return emptyCut();
  }
  return {
    cutterId: numberToFormString(cutDto.cutter_id),
    operatorId: numberToFormString(cutDto.operator_id),
  };
}

function mapDieCutFromDto(dieCutDto) {
  if (!dieCutDto) {
    return emptyDieCutOperation();
  }
  return {
    operatorId: numberToFormString(dieCutDto.operator_id),
  };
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

export function applyOperationCatalogDefaults(step, operation, catalogs, block) {
  if (step === "print") {
    return {
      ...operation,
      printerId: operation.printerId || catalogFirstId(catalogs.printers),
      operatorId:
        operation.operatorId || catalogFirstId(catalogs.pressOperators),
    };
  }
  if (step === "laminate") {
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
  if (step === "cut") {
    return {
      ...operation,
      cutterId: operation.cutterId || catalogFirstId(catalogs.cutters),
      operatorId:
        operation.operatorId || catalogFirstId(catalogs.cutterOperators),
    };
  }
  if (step === "die_cut") {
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

function targetFieldsFromFormatRow(row) {
  return {
    targetFormatId: row.id,
    targetManual: false,
    target: {
      name: row.name,
      width: String(row.width),
      height: String(row.height),
    },
  };
}

function applyTargetCatalogDefaults(block, catalogs) {
  const rows = catalogs.formats ?? [];
  if (rows.length === 0) {
    return {
      ...block,
      targetManual: true,
      targetFormatId: "",
      target: { ...block.target, name: "" },
    };
  }
  if (block.targetManual) {
    return {
      ...block,
      targetFormatId: "",
      target: { ...block.target, name: "" },
    };
  }
  const selected = rows.find((row) => row.id === block.targetFormatId);
  if (selected) {
    return {
      ...block,
      ...targetFieldsFromFormatRow(selected),
    };
  }
  if (block.targetFormatId === "" || block.targetFormatId === undefined) {
    return {
      ...block,
      targetManual: false,
      ...targetFieldsFromFormatRow(rows[0]),
    };
  }
  return {
    ...block,
    targetManual: true,
    targetFormatId: "",
    target: { ...block.target, name: "" },
  };
}

function blockFieldsFromEdgesRow(row) {
  return {
    edgesCatalogId: String(row.id),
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
    chromaCatalogId: String(row.id),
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
      chromaCatalogId: "",
    };
  }
  if (block.chromaManual) {
    return {
      ...block,
      chromaCatalogId: "",
      chromaName: String(block.chromaName ?? ""),
    };
  }
  const selected = rows.find(
    (row) => String(row.id) === block.chromaCatalogId,
  );
  if (selected) {
    return {
      ...block,
      ...chromaFieldsFromRow(selected),
    };
  }
  if (
    block.chromaCatalogId === "" ||
    block.chromaCatalogId === undefined
  ) {
    return {
      ...block,
      ...chromaFieldsFromRow(rows[0]),
    };
  }
  return {
    ...block,
    chromaManual: true,
    chromaCatalogId: "",
  };
}

function applyEdgesCatalogDefaults(block, catalogs) {
  const rows = catalogs.edges ?? [];
  if (rows.length === 0) {
    return {
      ...block,
      edgesCatalogId: "",
      edgesName: "",
      edgesManual: true,
    };
  }
  if (block.edgesManual) {
    return {
      ...block,
      edgesCatalogId: "",
      edgesName: String(block.edgesName ?? ""),
    };
  }
  const selected = rows.find(
    (row) => String(row.id) === block.edgesCatalogId,
  );
  if (selected) {
    return {
      ...block,
      edgesManual: false,
      ...blockFieldsFromEdgesRow(selected),
    };
  }
  if (
    block.edgesCatalogId === "" ||
    block.edgesCatalogId === undefined
  ) {
    return {
      ...block,
      edgesManual: false,
      ...blockFieldsFromEdgesRow(rows[0]),
    };
  }
  return {
    ...block,
    edgesManual: true,
    edgesCatalogId: "",
  };
}

export function applyBlockCatalogDefaults(block, catalogs) {
  let next = applyTargetCatalogDefaults({ ...block }, catalogs);
  next = applyEdgesCatalogDefaults(next, catalogs);
  next = applyChromaCatalogDefaults(next, catalogs);
  if (isLaminationActive(next.lamination)) {
    next = {
      ...next,
      filmId: next.filmId || catalogFirstId(catalogs.films),
    };
  }
  return {
    ...next,
    print: applyOperationCatalogDefaults("print", next.print, catalogs, next),
    cut: applyOperationCatalogDefaults("cut", next.cut, catalogs, next),
    laminate: applyOperationCatalogDefaults(
      "laminate",
      next.laminate,
      catalogs,
      next,
    ),
    dieCutOperation: applyOperationCatalogDefaults(
      "die_cut",
      next.dieCutOperation,
      catalogs,
      next,
    ),
  };
}

function applyBindingCatalogDefaults(binding, catalogs) {
  const base = binding ?? emptyBinding();
  const type = base.type;
  if (type === "STAPLE") {
    return {
      ...base,
      stapleId: base.stapleId || catalogFirstId(catalogs?.staples),
      stapleOperatorId:
        base.stapleOperatorId || catalogFirstId(catalogs?.stapleOperators),
      stapleBinderId:
        base.stapleBinderId || catalogFirstId(catalogs?.stapleBinders),
    };
  }
  if (type === "GLUE") {
    return {
      ...base,
      glueId: base.glueId || catalogFirstId(catalogs?.glues),
      glueOperatorId:
        base.glueOperatorId || catalogFirstId(catalogs?.glueOperators),
      glueBinderId: base.glueBinderId || catalogFirstId(catalogs?.glueBinders),
    };
  }
  if (type === "SPIRAL") {
    return {
      ...base,
      springId: base.springId || catalogFirstId(catalogs?.springs),
      spiralOperatorId:
        base.spiralOperatorId || catalogFirstId(catalogs?.spiralOperators),
      spiralBinderId:
        base.spiralBinderId || catalogFirstId(catalogs?.spiralBinders),
    };
  }
  return base;
}

export function applyCatalogDefaultsToForm(form, catalogs) {
  return {
    ...form,
    binding: applyBindingCatalogDefaults(form.binding, catalogs),
    blocks: form.blocks.map((block) =>
      applyBlockCatalogDefaults(block, catalogs),
    ),
  };
}

function mapChromaFromDto(chroma) {
  const name = chroma?.name ?? "";
  const cyan = chroma?.cyan ?? 0;
  const magenta = chroma?.magenta ?? 0;
  const yellow = chroma?.yellow ?? 0;
  const black = chroma?.black ?? 0;
  return {
    chromaManual: false,
    chromaCatalogId: chromaCatalogId(name, cyan, magenta, yellow, black),
    chromaName: name,
    cyan: chroma?.cyan != null ? numberToFormString(chroma.cyan) : "",
    magenta:
      chroma?.magenta != null ? numberToFormString(chroma.magenta) : "",
    yellow: chroma?.yellow != null ? numberToFormString(chroma.yellow) : "",
    black: chroma?.black != null ? numberToFormString(chroma.black) : "",
  };
}

function mapTargetFromDto(target) {
  const name = target?.name ?? "";
  const width = numberToFormString(target?.width ?? 0);
  const height = numberToFormString(target?.height ?? 0);
  const trimmedName = name.trim();
  return {
    target: { name, width, height },
    targetFormatId:
      trimmedName !== ""
        ? formatCatalogId(name, target.height, target.width)
        : "",
    targetManual: trimmedName === "",
  };
}

function mapBlockFromDto(block) {
  const specification = block.specification;
  const pressSheet = block.press_sheet;
  const edges = specification.edges;
  return {
    clientKey: newClientKey(),
    count: numberToFormString(block.count),
    ...mapTargetFromDto(specification.target),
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
    edgesManual: false,
    edgesCatalogId: edgesCatalogId(
      edges?.name ?? "",
      edges?.bleeds ?? 0,
      edges?.spacing ?? 0,
    ),
    edgesName: edges?.name ?? "",
    bleeds: numberToFormString(edges?.bleeds ?? 0),
    spacing: numberToFormString(edges?.spacing ?? 0),
    print: mapPrintFromDto(block.print),
    laminate: mapLaminateFromDto(block.laminate),
    dieCutOperation: mapDieCutFromDto(block.die_cut),
    cut: mapCutFromDto(block.cut),
  };
}

function mapBindingFromDto(bindingDto) {
  if (!bindingDto) {
    return emptyBinding();
  }
  return {
    type: String(bindingDto.type ?? ""),
    side: String(bindingDto.side ?? ""),
    stapleId:
      bindingDto.staple_id != null
        ? numberToFormString(bindingDto.staple_id)
        : "",
    stapleOperatorId:
      bindingDto.staple_operator_id != null
        ? numberToFormString(bindingDto.staple_operator_id)
        : "",
    stapleBinderId:
      bindingDto.staple_binder_id != null
        ? numberToFormString(bindingDto.staple_binder_id)
        : "",
    stapleCount:
      bindingDto.staple_count != null
        ? numberToFormString(bindingDto.staple_count)
        : "",
    glueId:
      bindingDto.glue_id != null ? numberToFormString(bindingDto.glue_id) : "",
    glueOperatorId:
      bindingDto.glue_operator_id != null
        ? numberToFormString(bindingDto.glue_operator_id)
        : "",
    glueBinderId:
      bindingDto.glue_binder_id != null
        ? numberToFormString(bindingDto.glue_binder_id)
        : "",
    springId:
      bindingDto.spring_id != null
        ? numberToFormString(bindingDto.spring_id)
        : "",
    spiralOperatorId:
      bindingDto.spiral_operator_id != null
        ? numberToFormString(bindingDto.spiral_operator_id)
        : "",
    spiralBinderId:
      bindingDto.spiral_binder_id != null
        ? numberToFormString(bindingDto.spiral_binder_id)
        : "",
    salary: bindingDto.salary != null ? String(bindingDto.salary) : "",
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
    binding: mapBindingFromDto(order.product?.binding),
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

export { emptyLaminate as emptyLaminateOperation, emptyDieCutOperation };