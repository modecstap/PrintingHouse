import { applyOperationCatalogDefaults } from "./apply-catalogs";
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
  paperFiltersAfterDensityChange,
  paperFiltersAfterTypeChange,
  pressSheetForTypeAndDensity,
} from "./sheet-paper-filters";

export function blockAfterLaminationChange(block, lamination, catalogs) {
  let nextLaminate = block.laminate;
  let filmId = block.filmId;
  const nextBlock = { ...block, lamination };
  if (isLaminationActive(lamination)) {
    nextLaminate = applyOperationCatalogDefaults(
      "laminate",
      block.laminate,
      catalogs,
      nextBlock,
    );
    if (!filmId) {
      const firstFilm = catalogs.films?.[0];
      if (firstFilm) {
        filmId = String(firstFilm.id);
      }
    }
  } else {
    nextLaminate = emptyLaminateOperation();
    filmId = "";
  }
  return {
    ...block,
    lamination,
    laminate: nextLaminate,
    filmId,
  };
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

export {
  blockAfterChromaSelect,
  blockAfterEdgesSelect,
  blockAfterTargetFormatSelect,
} from "./catalog-or-manual";

export function blockAfterFilmSelect(block, filmId) {
  return { ...block, filmId };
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