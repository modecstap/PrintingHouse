import { requestJson } from "./api";
import { errorText } from "./error-text";
import {
  toChromaList,
  toCutterList,
  toEdgesList,
  toFormatList,
  toFilmList,
  toLaminatorList,
  toNamedPriceList,
  toOperatorList,
  toPrinterList,
  toSheetList,
  toSpringList,
  toStartupMachineList,
} from "./catalog-parsers";

export const CATALOGS = [
  { key: "printers", path: "/api/equipment/printers", parseList: toPrinterList },
  { key: "laminators", path: "/api/equipment/laminators", parseList: toLaminatorList },
  { key: "cutters", path: "/api/equipment/cutters", parseList: toCutterList },
  {
    key: "stapleBinders",
    path: "/api/equipment/staple-binders",
    parseList: toStartupMachineList,
  },
  {
    key: "glueBinders",
    path: "/api/equipment/glue-binders",
    parseList: toStartupMachineList,
  },
  {
    key: "spiralBinders",
    path: "/api/equipment/spiral-binders",
    parseList: toStartupMachineList,
  },
  {
    key: "pressOperators",
    path: "/api/staff/press-operators",
    parseList: toOperatorList,
  },
  {
    key: "laminatorOperators",
    path: "/api/staff/laminator-operators",
    parseList: toOperatorList,
  },
  {
    key: "cutterOperators",
    path: "/api/staff/cutter-operators",
    parseList: toOperatorList,
  },
  {
    key: "dieCutOperators",
    path: "/api/staff/die-cut-operators",
    parseList: toOperatorList,
  },
  {
    key: "stapleOperators",
    path: "/api/staff/staple-operators",
    parseList: toOperatorList,
  },
  {
    key: "glueOperators",
    path: "/api/staff/glue-operators",
    parseList: toOperatorList,
  },
  {
    key: "spiralOperators",
    path: "/api/staff/spiral-operators",
    parseList: toOperatorList,
  },
  { key: "sheets", path: "/api/materials/sheets", parseList: toSheetList },
  { key: "films", path: "/api/materials/films", parseList: toFilmList },
  { key: "staples", path: "/api/materials/staples", parseList: toNamedPriceList },
  { key: "glues", path: "/api/materials/glues", parseList: toNamedPriceList },
  { key: "springs", path: "/api/materials/springs", parseList: toSpringList },
  { key: "edges", path: "/api/edges", parseList: toEdgesList },
  { key: "chroma", path: "/api/chroma", parseList: toChromaList },
  { key: "formats", path: "/api/formats", parseList: toFormatList },
];

export function emptyCatalogs() {
  return Object.fromEntries(CATALOGS.map(({ key }) => [key, []]));
}

export async function loadCatalogs(signal) {
  const settled = await Promise.allSettled(
    CATALOGS.map(({ path, parseList }) =>
      requestJson(path, { signal }).then(parseList),
    ),
  );

  const catalogs = {};
  const errors = {};
  let firstError = null;

  settled.forEach((result, index) => {
    const { key } = CATALOGS[index];
    if (result.status === "fulfilled") {
      catalogs[key] = result.value;
    } else {
      catalogs[key] = [];
      const message = errorText(result.reason, String(result.reason));
      errors[key] = message;
      if (!firstError) {
        firstError = message;
      }
    }
  });

  return { catalogs, error: firstError, errors };
}

export async function fetchCatalogList(path, signal) {
  const entry = CATALOGS.find((catalog) => catalog.path === path);
  if (!entry) {
    throw new Error(`Нет загрузчика каталога для пути: ${path}`);
  }
  const data = await requestJson(path, { signal });
  return entry.parseList(data);
}