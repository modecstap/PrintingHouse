import { applyOperationCatalogDefaults } from "./apply-catalogs";
import {
  reconcileLaminationSelections,
} from "./lamination-compatibility";
import {
  emptyDieCutOperation,
  emptyLaminateOperation,
  emptyPaperFields,
  assignPressSheet,
  emptyPressSheet,
  isLaminationActive,
  pressSheetSnapshotFromSheet,
} from "./form";
import {
  blockAfterChromaSelect as blockAfterChromaSelectBase,
  blockAfterEdgesSelect as blockAfterEdgesSelectBase,
  blockAfterTargetFormatSelect as blockAfterTargetFormatSelectBase,
} from "./catalog-or-manual";
import {
  paperFiltersAfterDensityChange,
  paperFiltersAfterTypeChange,
  pressSheetForTypeAndDensity,
} from "./sheet-paper-filters";

export function blockAfterLaminationChange(block, lamination, catalogs) {
  if (!isLaminationActive(lamination)) {
    return {
      ...block,
      lamination,
      laminate: emptyLaminateOperation(),
      filmKind: "",
      filmCoating: "",
      filmDensity: "",
      filmId: "",
    };
  }
  let next = reconcileLaminationSelections(
    { ...block, lamination },
    catalogs,
  );
  next = {
    ...next,
    laminate: applyOperationCatalogDefaults(
      "laminate",
      next.laminate,
      catalogs,
      next,
    ),
  };
  return next;
}

export function blockAfterDieCutChange(block, dieCut, catalogs) {
  let nextDieCutOperation;
  if (dieCut) {
    nextDieCutOperation = applyOperationCatalogDefaults(
      "die_cut",
      block.dieCutOperation,
      catalogs,
      { ...block, dieCut: true },
    );
  } else {
    nextDieCutOperation = emptyDieCutOperation();
  }
  return {
    ...block,
    dieCut,
    dieCutOperation: nextDieCutOperation,
  };
}

export function blockAfterChromaSelect(block, selectedId, chromaRows) {
  return blockAfterChromaSelectBase(block, selectedId, chromaRows);
}

export function blockAfterEdgesSelect(block, selectedId, edgesRows) {
  return blockAfterEdgesSelectBase(block, selectedId, edgesRows);
}

function blockAfterTargetChange(block, catalogs) {
  if (!catalogs || !isLaminationActive(block.lamination)) {
    return block;
  }
  return reconcileLaminationSelections(block, catalogs);
}

export function blockAfterTargetFormatSelect(block, formatId, formatRows, catalogs) {
  const next = blockAfterTargetFormatSelectBase(block, formatId, formatRows);
  if (next === null) {
    return null;
  }
  return blockAfterTargetChange(next, catalogs);
}

export function blockAfterTargetSizeChange(block, targetPatch, catalogs) {
  const next = {
    ...block,
    target: { ...block.target, ...targetPatch },
  };
  return blockAfterTargetChange(next, catalogs);
}

export function blockAfterFilmKindChange(block, filmKind, catalogs) {
  if (!filmKind) {
    return {
      ...block,
      filmKind: "",
      filmCoating: "",
      filmDensity: "",
      filmId: "",
      laminate: { ...block.laminate, laminatorId: "" },
    };
  }
  const lamination = filmKind === "PACKET" ? "ONE_ONE" : block.lamination;
  return reconcileLaminationSelections(
    {
      ...block,
      filmKind,
      filmCoating: "",
      filmDensity: "",
      filmId: "",
      lamination,
    },
    catalogs,
  );
}

export function blockAfterFilmCoatingChange(block, filmCoating, catalogs) {
  if (!filmCoating) {
    return {
      ...block,
      filmCoating: "",
      filmDensity: "",
      filmId: "",
      laminate: { ...block.laminate, laminatorId: "" },
    };
  }
  return reconcileLaminationSelections(
    { ...block, filmCoating, filmDensity: "", filmId: "" },
    catalogs,
  );
}

export function blockAfterFilmDensityChange(block, filmDensity, catalogs) {
  if (!filmDensity) {
    return {
      ...block,
      filmDensity: "",
      filmId: "",
      laminate: { ...block.laminate, laminatorId: "" },
    };
  }
  return reconcileLaminationSelections(
    { ...block, filmDensity, filmId: "" },
    catalogs,
  );
}

export function blockAfterFilmSelect(block, filmId, catalogs) {
  const films = catalogs?.films ?? [];
  const selected =
    films.find((row) => String(row.id) === String(filmId)) ?? null;
  const lamination =
    selected?.kind === "PACKET" ? "ONE_ONE" : block.lamination;
  const filmKind = selected?.kind ?? block.filmKind;
  const filmCoating = selected?.coating?.name ?? block.filmCoating;
  const filmDensity =
    selected?.density != null
      ? String(selected.density)
      : block.filmDensity;
  return reconcileLaminationSelections(
    { ...block, filmId, filmKind, filmCoating, filmDensity, lamination },
    catalogs,
  );
}

export function blockAfterLaminateOperationChange(block, laminate, catalogs) {
  if (!isLaminationActive(block.lamination)) {
    return { ...block, laminate };
  }
  let next = reconcileLaminationSelections({ ...block, laminate }, catalogs);
  next = {
    ...next,
    laminate: applyOperationCatalogDefaults(
      "laminate",
      next.laminate,
      catalogs,
      next,
    ),
  };
  return next;
}

export function blockAfterPaperSheetSelect(block, sheetId, sheets) {
  if (sheetId === "") {
    return assignPressSheet(block, emptyPressSheet());
  }
  const sheet = sheets.find((row) => String(row.id) === sheetId);
  if (!sheet) {
    return assignPressSheet(block, { ...emptyPressSheet(), id: sheetId });
  }
  return assignPressSheet(block, pressSheetSnapshotFromSheet(sheet));
}

export function blockAfterPaperTypeChange(block, nextType, sheets) {
  const nextFilters = paperFiltersAfterTypeChange(
    sheets,
    block.paperDensity,
    nextType,
  );
  const next = {
    ...block,
    paperType: nextFilters.paperType,
    paperDensity: nextFilters.paperDensity,
  };
  const sheet = pressSheetForTypeAndDensity(
    sheets,
    next.paperType,
    next.paperDensity,
    next.pressSheet,
  );
  return assignPressSheet(
    next,
    sheet ? pressSheetSnapshotFromSheet(sheet) : emptyPressSheet(),
  );
}

export function blockAfterPaperDensityChange(block, nextDensity, sheets) {
  const nextFilters = paperFiltersAfterDensityChange(
    sheets,
    block.paperType,
    nextDensity,
  );
  const next = {
    ...block,
    paperDensity: nextFilters.paperDensity,
    paperType: nextFilters.paperType,
  };
  const sheet = pressSheetForTypeAndDensity(
    sheets,
    next.paperType,
    next.paperDensity,
    next.pressSheet,
  );
  return assignPressSheet(
    next,
    sheet ? pressSheetSnapshotFromSheet(sheet) : emptyPressSheet(),
  );
}