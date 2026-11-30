import { requestJson } from "./api";
import {
  toChroma,
  toCutter,
  toEdges,
  toFormat,
  toFilm,
  toSpring,
  toLaminator,
  toNamedPrice,
  toOperator,
  toPrinter,
  toSheet,
  toStartupMachine,
} from "./catalog-parsers";

export async function fetchPrinters(signal) {
  const data = await requestJson("/api/equipment/printers", { signal });
  return data.map(toPrinter);
}

export async function fetchLaminators(signal) {
  const data = await requestJson("/api/equipment/laminators", { signal });
  return data.map(toLaminator);
}

export async function fetchCutters(signal) {
  const data = await requestJson("/api/equipment/cutters", { signal });
  return data.map(toCutter);
}

export async function fetchStapleBinders(signal) {
  const data = await requestJson("/api/equipment/staple-binders", { signal });
  return data.map(toStartupMachine);
}

export async function fetchGlueBinders(signal) {
  const data = await requestJson("/api/equipment/glue-binders", { signal });
  return data.map(toStartupMachine);
}

export async function fetchSpiralBinders(signal) {
  const data = await requestJson("/api/equipment/spiral-binders", { signal });
  return data.map(toStartupMachine);
}

export async function fetchPressOperators(signal) {
  const data = await requestJson("/api/staff/press-operators", { signal });
  return data.map(toOperator);
}

export async function fetchLaminatorOperators(signal) {
  const data = await requestJson("/api/staff/laminator-operators", { signal });
  return data.map(toOperator);
}

export async function fetchCutterOperators(signal) {
  const data = await requestJson("/api/staff/cutter-operators", { signal });
  return data.map(toOperator);
}

export async function fetchDieCutOperators(signal) {
  const data = await requestJson("/api/staff/die-cut-operators", { signal });
  return data.map(toOperator);
}

export async function fetchStapleOperators(signal) {
  const data = await requestJson("/api/staff/staple-operators", { signal });
  return data.map(toOperator);
}

export async function fetchGlueOperators(signal) {
  const data = await requestJson("/api/staff/glue-operators", { signal });
  return data.map(toOperator);
}

export async function fetchSpiralOperators(signal) {
  const data = await requestJson("/api/staff/spiral-operators", { signal });
  return data.map(toOperator);
}

export async function fetchSheets(signal) {
  const data = await requestJson("/api/materials/sheets", { signal });
  return data.map(toSheet);
}

export async function fetchFilms(signal) {
  const data = await requestJson("/api/materials/films", { signal });
  return data.map(toFilm);
}

export async function fetchStaples(signal) {
  const data = await requestJson("/api/materials/staples", { signal });
  return data.map(toNamedPrice);
}

export async function fetchGlues(signal) {
  const data = await requestJson("/api/materials/glues", { signal });
  return data.map(toNamedPrice);
}

export async function fetchSprings(signal) {
  const data = await requestJson("/api/materials/springs", { signal });
  return data.map(toSpring);
}

export async function fetchEdges(signal) {
  const data = await requestJson("/api/edges", { signal });
  return data.map(toEdges);
}

export async function fetchChroma(signal) {
  const data = await requestJson("/api/chroma", { signal });
  return data.map(toChroma);
}

export async function fetchFormats(signal) {
  const data = await requestJson("/api/formats", { signal });
  return data.map(toFormat).filter((row) => row.name.trim() !== "");
}

const CATALOG_LOADERS = [
  ["printers", fetchPrinters],
  ["laminators", fetchLaminators],
  ["cutters", fetchCutters],
  ["stapleBinders", fetchStapleBinders],
  ["glueBinders", fetchGlueBinders],
  ["spiralBinders", fetchSpiralBinders],
  ["pressOperators", fetchPressOperators],
  ["laminatorOperators", fetchLaminatorOperators],
  ["cutterOperators", fetchCutterOperators],
  ["dieCutOperators", fetchDieCutOperators],
  ["stapleOperators", fetchStapleOperators],
  ["glueOperators", fetchGlueOperators],
  ["spiralOperators", fetchSpiralOperators],
  ["sheets", fetchSheets],
  ["films", fetchFilms],
  ["staples", fetchStaples],
  ["glues", fetchGlues],
  ["springs", fetchSprings],
  ["edges", fetchEdges],
  ["chroma", fetchChroma],
  ["formats", fetchFormats],
];

/** @type {Record<string, (signal?: AbortSignal) => Promise<unknown[]>>} */
export const CATALOG_LIST_LOADERS = {
  "/api/equipment/printers": fetchPrinters,
  "/api/equipment/laminators": fetchLaminators,
  "/api/equipment/cutters": fetchCutters,
  "/api/equipment/staple-binders": fetchStapleBinders,
  "/api/equipment/glue-binders": fetchGlueBinders,
  "/api/equipment/spiral-binders": fetchSpiralBinders,
  "/api/staff/press-operators": fetchPressOperators,
  "/api/staff/laminator-operators": fetchLaminatorOperators,
  "/api/staff/cutter-operators": fetchCutterOperators,
  "/api/staff/die-cut-operators": fetchDieCutOperators,
  "/api/staff/staple-operators": fetchStapleOperators,
  "/api/staff/glue-operators": fetchGlueOperators,
  "/api/staff/spiral-operators": fetchSpiralOperators,
  "/api/materials/sheets": fetchSheets,
  "/api/materials/films": fetchFilms,
  "/api/materials/staples": fetchStaples,
  "/api/materials/glues": fetchGlues,
  "/api/materials/springs": fetchSprings,
  "/api/edges": fetchEdges,
  "/api/chroma": fetchChroma,
};

function failureMessage(reason) {
  return reason instanceof Error ? reason.message : String(reason);
}

export async function loadCatalogs(signal) {
  const settled = await Promise.allSettled(
    CATALOG_LOADERS.map(([, loader]) => loader(signal)),
  );

  const catalogs = {};
  const errors = {};
  let firstError = null;

  settled.forEach((result, index) => {
    const [key] = CATALOG_LOADERS[index];
    if (result.status === "fulfilled") {
      catalogs[key] = result.value;
    } else {
      catalogs[key] = [];
      const message = failureMessage(result.reason);
      errors[key] = message;
      if (!firstError) {
        firstError = message;
      }
    }
  });

  return { catalogs, error: firstError, errors };
}

export async function fetchCatalogList(path, signal) {
  const loader = CATALOG_LIST_LOADERS[path];
  if (!loader) {
    throw new Error(`Нет загрузчика каталога для пути: ${path}`);
  }
  return loader(signal);
}
