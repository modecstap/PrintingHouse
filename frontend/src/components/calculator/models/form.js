export function newClientKey() {
  return crypto.randomUUID();
}

export function emptyPrint() {
  return {
    printerId: "",
    operatorId: "",
  };
}

export function emptyLaminate() {
  return {
    laminatorId: "",
    operatorId: "",
  };
}

export function emptyCut() {
  return {
    cutterId: "",
    operatorId: "",
  };
}

export function emptyDieCutOperation() {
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
    pressSheet: emptyPressSheet(),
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
    markup: "80",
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

export function catalogFirstId(items) {
  return items?.length > 0 ? String(items[0].id) : "";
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
    partsMarkup: "80",
    bindingMarkup: "80",
    binding: emptyBinding(),
    blocks: [emptyBlock()],
    additionalWorks: [],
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

export function emptySheetFormat() {
  return { name: "", width: "0", height: "0" };
}

export function emptyPressSheet() {
  return {
    id: "",
    paper: emptyPaperFields(),
    format: emptySheetFormat(),
  };
}

export function pressSheetSnapshotFromSheet(sheet) {
  if (!sheet) {
    return emptyPressSheet();
  }
  return {
    id: String(sheet.id),
    paper: paperFromSheet(sheet),
    format: sheetFormatFromSheet(sheet),
  };
}

export function catalogPressSheetRef(sheet) {
  return {
    id: String(sheet.id),
    paper: null,
    format: null,
  };
}

export function assignPressSheet(block, pressSheet) {
  return {
    ...block,
    pressSheet: pressSheet ?? emptyPressSheet(),
  };
}

export function pressSheetWriteFields(pressSheet, sheets) {
  const base = pressSheet ?? emptyPressSheet();
  const id = base.id ?? "";
  if (base.paper != null && base.format != null) {
    return { id, paper: base.paper, format: base.format };
  }
  if (id && sheets?.length) {
    const sheet = sheets.find((row) => String(row.id) === String(id));
    if (sheet) {
      return {
        id,
        paper: paperFromSheet(sheet),
        format: sheetFormatFromSheet(sheet),
      };
    }
  }
  return {
    id,
    paper: base.paper ?? emptyPaperFields(),
    format: base.format ?? emptySheetFormat(),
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

export function isManualEdgesBlock(block) {
  return Boolean(block.edgesManual);
}

export { emptyLaminate as emptyLaminateOperation };