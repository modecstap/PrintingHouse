import { applyOperationCatalogDefaults } from "./apply-catalogs";
import {
  emptyDieCutOperation,
  emptyFilmFields,
  emptyLaminateOperation,
  emptyPaperFields,
  assignPressSheet,
  emptyPressSheet,
  filmOptionFromCatalog,
  isLaminationActive,
  pressSheetSnapshotFromSheet,
} from "./form";
import {
  paperFiltersAfterDensityChange,
  paperFiltersAfterTypeChange,
  pressSheetForTypeAndDensity,
} from "./sheet-paper-filters";

export function resolveFilmId(filmId, film, films) {
  if (filmId) {
    return filmId;
  }
  const match = films.find(
    (row) =>
      row.name === film.name &&
      row.price === film.price &&
      String(row.density) === String(film.density),
  );
  return match ? String(match.id) : "";
}

export function blockAfterLaminationChange(block, lamination, catalogs) {
  let nextLaminate = block.laminate;
  let filmId = block.filmId;
  let film = block.film;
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
        film = filmOptionFromCatalog(firstFilm);
      }
    }
  } else {
    nextLaminate = emptyLaminateOperation();
    filmId = "";
    film = emptyFilmFields();
  }
  return {
    ...block,
    lamination,
    laminate: nextLaminate,
    filmId,
    film,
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

export function blockAfterTargetFormatSelect(block, formatId, formatRows) {
  if (formatId === "") {
    return {
      ...block,
      targetManual: true,
      targetFormatId: "",
      target: { ...block.target, name: "" },
    };
  }
  const row = formatRows.find((item) => item.id === formatId);
  if (!row) {
    return null;
  }
  return {
    ...block,
    targetFormatId: formatId,
    targetManual: false,
    target: {
      name: row.name,
      width: String(row.width),
      height: String(row.height),
    },
  };
}

export function blockAfterChromaSelect(block, chromaCatalogId, chromaRows) {
  if (chromaCatalogId === "") {
    return {
      ...block,
      chromaManual: true,
      chromaCatalogId: "",
      chromaName: "",
    };
  }
  const row = chromaRows.find((item) => String(item.id) === chromaCatalogId);
  if (!row) {
    return null;
  }
  return {
    ...block,
    chromaCatalogId,
    chromaName: row.name,
    chromaManual: false,
    cyan: String(row.cyan),
    magenta: String(row.magenta),
    yellow: String(row.yellow),
    black: String(row.black),
  };
}

export function blockAfterEdgesSelect(block, edgesCatalogId, edgesRows) {
  if (edgesCatalogId === "") {
    return {
      ...block,
      edgesCatalogId: "",
      edgesName: "",
      edgesManual: true,
    };
  }
  const row = edgesRows.find((item) => String(item.id) === edgesCatalogId);
  if (!row) {
    return null;
  }
  return {
    ...block,
    edgesCatalogId,
    edgesName: row.name,
    edgesManual: false,
    bleeds: String(row.bleeds),
    spacing: String(row.spacing),
  };
}

export function blockAfterFilmSelect(block, filmId, films) {
  if (filmId === "") {
    return {
      ...block,
      filmId: "",
      film: emptyFilmFields(),
    };
  }
  const film = films.find((row) => String(row.id) === filmId);
  if (!film) {
    return { ...block, filmId };
  }
  return {
    ...block,
    filmId,
    film: filmOptionFromCatalog(film),
  };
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