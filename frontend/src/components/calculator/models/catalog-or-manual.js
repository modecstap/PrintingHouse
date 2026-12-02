import {
  chromaCatalogId,
  edgesCatalogId,
  formatCatalogId,
} from "../../../lib/catalog-parsers";

export function targetListId(block) {
  if (block.targetManual) {
    return "";
  }
  const name = String(block.target?.name ?? "").trim();
  if (name === "") {
    return "";
  }
  return formatCatalogId(
    block.target.name,
    block.target.height,
    block.target.width,
  );
}

export function edgesListId(block) {
  if (block.edgesManual) {
    return "";
  }
  const name = String(block.edgesName ?? "").trim();
  if (name === "") {
    return "";
  }
  return edgesCatalogId(block.edgesName, block.bleeds, block.spacing);
}

export function chromaListId(block) {
  if (block.chromaManual) {
    return "";
  }
  const name = String(block.chromaName ?? "").trim();
  if (name === "") {
    return "";
  }
  return chromaCatalogId(
    block.chromaName,
    block.cyan,
    block.magenta,
    block.yellow,
    block.black,
  );
}

function targetFieldsFromFormatRow(row) {
  return {
    targetManual: false,
    target: {
      name: row.name,
      width: String(row.width),
      height: String(row.height),
    },
  };
}

export function applyTargetCatalogOrManual(block, rows) {
  if (rows.length === 0) {
    return {
      ...block,
      targetManual: true,
      target: { ...block.target, name: "" },
    };
  }
  if (block.targetManual) {
    return {
      ...block,
      target: { ...block.target, name: "" },
    };
  }
  const listId = targetListId(block);
  const selected = rows.find((row) => row.id === listId);
  if (selected) {
    return {
      ...block,
      ...targetFieldsFromFormatRow(selected),
    };
  }
  if (listId === "") {
    return {
      ...block,
      targetManual: false,
      ...targetFieldsFromFormatRow(rows[0]),
    };
  }
  return {
    ...block,
    targetManual: true,
    target: { ...block.target, name: "" },
  };
}

function blockFieldsFromEdgesRow(row) {
  return {
    edgesName: row.name,
    bleeds: String(row.bleeds),
    spacing: String(row.spacing),
  };
}

export function applyEdgesCatalogOrManual(block, rows) {
  if (rows.length === 0) {
    return {
      ...block,
      edgesName: "",
      edgesManual: true,
    };
  }
  if (block.edgesManual) {
    return {
      ...block,
      edgesName: String(block.edgesName ?? ""),
    };
  }
  const listId = edgesListId(block);
  const selected = rows.find((row) => String(row.id) === listId);
  if (selected) {
    return {
      ...block,
      edgesManual: false,
      ...blockFieldsFromEdgesRow(selected),
    };
  }
  if (listId === "") {
    return {
      ...block,
      edgesManual: false,
      ...blockFieldsFromEdgesRow(rows[0]),
    };
  }
  return {
    ...block,
    edgesManual: true,
    edgesName: "",
  };
}

function chromaFieldsFromRow(row) {
  return {
    chromaName: row.name,
    chromaManual: false,
    cyan: String(row.cyan),
    magenta: String(row.magenta),
    yellow: String(row.yellow),
    black: String(row.black),
  };
}

export function applyChromaCatalogOrManual(block, rows) {
  if (rows.length === 0) {
    return {
      ...block,
      chromaManual: true,
    };
  }
  if (block.chromaManual) {
    return {
      ...block,
      chromaName: String(block.chromaName ?? ""),
    };
  }
  const listId = chromaListId(block);
  const selected = rows.find((row) => String(row.id) === listId);
  if (selected) {
    return {
      ...block,
      ...chromaFieldsFromRow(selected),
    };
  }
  if (listId === "") {
    return {
      ...block,
      ...chromaFieldsFromRow(rows[0]),
    };
  }
  return {
    ...block,
    chromaManual: true,
  };
}

export function blockAfterTargetFormatSelect(block, formatId, formatRows) {
  if (formatId === "") {
    return {
      ...block,
      targetManual: true,
      target: { ...block.target, name: "" },
    };
  }
  const row = formatRows.find((item) => item.id === formatId);
  if (!row) {
    return null;
  }
  return {
    ...block,
    targetManual: false,
    target: {
      name: row.name,
      width: String(row.width),
      height: String(row.height),
    },
  };
}

export function blockAfterChromaSelect(block, selectedId, chromaRows) {
  if (selectedId === "") {
    return {
      ...block,
      chromaManual: true,
      chromaName: "",
    };
  }
  const row = chromaRows.find((item) => String(item.id) === selectedId);
  if (!row) {
    return null;
  }
  return {
    ...block,
    ...chromaFieldsFromRow(row),
  };
}

export function blockAfterEdgesSelect(block, selectedId, edgesRows) {
  if (selectedId === "") {
    return {
      ...block,
      edgesName: "",
      edgesManual: true,
    };
  }
  const row = edgesRows.find((item) => String(item.id) === selectedId);
  if (!row) {
    return null;
  }
  return {
    ...block,
    edgesManual: false,
    ...blockFieldsFromEdgesRow(row),
  };
}