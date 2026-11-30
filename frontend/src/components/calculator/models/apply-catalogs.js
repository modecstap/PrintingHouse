import {
  catalogFirstId,
  emptyBinding,
  filmOptionFromCatalog,
  isLaminationActive,
  paperFromSheet,
  sheetFormatFromSheet,
} from "./form";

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

export function applyCatalogsToForm(formState, catalogs) {
  let next = applyCatalogDefaultsToForm(formState, catalogs);
  if (catalogs.sheets.length > 0) {
    next = applySheetsCatalogToForm(next, catalogs.sheets);
  }
  if (catalogs.films.length > 0) {
    next = applyFilmsCatalogToForm(next, catalogs.films);
  }
  return next;
}