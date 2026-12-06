export function toPrinter(raw) {
  if (typeof raw?.id !== "number") {
    throw new Error("printer: id must be a number");
  }
  if (typeof raw?.name !== "string") {
    throw new Error("printer: name must be a string");
  }
  if (typeof raw?.startup !== "string") {
    throw new Error("printer: startup must be a string");
  }
  if (typeof raw?.cyan !== "string") {
    throw new Error("printer: cyan must be a string");
  }
  if (typeof raw?.magenta !== "string") {
    throw new Error("printer: magenta must be a string");
  }
  if (typeof raw?.yellow !== "string") {
    throw new Error("printer: yellow must be a string");
  }
  if (typeof raw?.black !== "string") {
    throw new Error("printer: black must be a string");
  }
  return {
    id: raw.id,
    name: raw.name,
    startup: raw.startup,
    cyan: raw.cyan,
    magenta: raw.magenta,
    yellow: raw.yellow,
    black: raw.black,
  };
}

function toIdNameStartup(raw, modelName) {
  if (typeof raw?.id !== "number") {
    throw new Error(`${modelName}: id must be a number`);
  }
  if (typeof raw?.name !== "string") {
    throw new Error(`${modelName}: name must be a string`);
  }
  if (typeof raw?.startup !== "string") {
    throw new Error(`${modelName}: startup must be a string`);
  }
  return { id: raw.id, name: raw.name, startup: raw.startup };
}

export function toLaminator(raw) {
  const base = toIdNameStartup(raw, "laminator");
  if (raw?.kind !== "ROLL" && raw?.kind !== "PACKET") {
    throw new Error("laminator: kind must be ROLL or PACKET");
  }
  return { ...base, kind: raw.kind };
}

export function toCutter(raw) {
  if (typeof raw?.id !== "number") {
    throw new Error("cutter: id must be a number");
  }
  if (typeof raw?.name !== "string") {
    throw new Error("cutter: name must be a string");
  }
  if (typeof raw?.max_stack !== "number") {
    throw new Error("cutter: max_stack must be a number");
  }
  return { id: raw.id, name: raw.name, max_stack: raw.max_stack };
}

export function toOperator(raw) {
  if (typeof raw?.id !== "number") {
    throw new Error("operator: id must be a number");
  }
  if (typeof raw?.name !== "string") {
    throw new Error("operator: name must be a string");
  }
  if (typeof raw?.salary_by_operation !== "string") {
    throw new Error("operator: salary_by_operation must be a string");
  }
  return {
    id: raw.id,
    name: raw.name,
    salary_by_operation: raw.salary_by_operation,
  };
}

function parsePaperThickness(value) {
  if (typeof value === "number" && Number.isFinite(value)) {
    return value;
  }
  if (typeof value === "string") {
    const trimmed = value.trim();
    if (/^-?\d+(\.\d{1,2})?$/.test(trimmed)) {
      return Number(trimmed);
    }
  }
  return null;
}

export function toSheet(raw) {
  if (typeof raw?.id !== "number") {
    throw new Error("sheet: id must be a number");
  }
  const paper = raw?.paper;
  if (typeof paper?.name !== "string") {
    throw new Error("sheet: paper.name must be a string");
  }
  if (typeof paper?.density !== "number") {
    throw new Error("sheet: paper.density must be a number");
  }
  const thickness = parsePaperThickness(paper?.thickness);
  if (thickness === null) {
    throw new Error("sheet: paper.thickness must be a number");
  }
  if (typeof paper?.price_per_kilo !== "string") {
    throw new Error("sheet: paper.price_per_kilo must be a string");
  }
  const format = raw?.format;
  if (typeof format?.name !== "string") {
    throw new Error("sheet: format.name must be a string");
  }
  if (typeof format?.height !== "number") {
    throw new Error("sheet: format.height must be a number");
  }
  if (typeof format?.width !== "number") {
    throw new Error("sheet: format.width must be a number");
  }
  return {
    id: raw.id,
    paper: {
      name: paper.name,
      density: paper.density,
      thickness,
      price_per_kilo: paper.price_per_kilo,
    },
    format: {
      name: format.name,
      height: format.height,
      width: format.width,
    },
  };
}

export function formatCatalogId(name, height, width) {
  return `${name}\u241f${height}\u241f${width}`;
}

export function toFormat(raw) {
  if (typeof raw?.name !== "string") {
    throw new Error("format: name must be a string");
  }
  if (typeof raw?.height !== "number") {
    throw new Error("format: height must be a number");
  }
  if (typeof raw?.width !== "number") {
    throw new Error("format: width must be a number");
  }
  return {
    id: formatCatalogId(raw.name, raw.height, raw.width),
    name: raw.name,
    height: raw.height,
    width: raw.width,
  };
}

export function toFormatList(raw) {
  return toList(raw, toFormat, "format").filter(
    (row) => row.name.trim() !== "",
  );
}

export function toCoating(raw) {
  if (typeof raw?.name !== "string") {
    throw new Error("coating: name must be a string");
  }
  return {
    id: raw.name,
    name: raw.name,
  };
}

export function toCoatingList(raw) {
  return toList(raw, toCoating, "coating");
}

export function edgesCatalogId(name, bleeds, spacing) {
  return `${name}\u241f${bleeds}\u241f${spacing}`;
}

export function toEdges(raw) {
  if (typeof raw?.name !== "string") {
    throw new Error("edges: name must be a string");
  }
  if (typeof raw?.bleeds !== "number") {
    throw new Error("edges: bleeds must be a number");
  }
  if (typeof raw?.spacing !== "number") {
    throw new Error("edges: spacing must be a number");
  }
  return {
    id: edgesCatalogId(raw.name, raw.bleeds, raw.spacing),
    name: raw.name,
    bleeds: raw.bleeds,
    spacing: raw.spacing,
  };
}

function parseFilmFormat(raw, modelName) {
  const format = raw?.format;
  if (format == null || typeof format !== "object") {
    throw new Error(`${modelName}: format must be an object for PACKET`);
  }
  if (typeof format.name !== "string") {
    throw new Error(`${modelName}: format.name must be a string`);
  }
  if (typeof format.width !== "number") {
    throw new Error(`${modelName}: format.width must be a number`);
  }
  if (typeof format.height !== "number") {
    throw new Error(`${modelName}: format.height must be a number`);
  }
  return {
    name: format.name,
    width: format.width,
    height: format.height,
  };
}

export function toFilm(raw) {
  if (typeof raw?.id !== "number") {
    throw new Error("film: id must be a number");
  }
  if (typeof raw?.name !== "string") {
    throw new Error("film: name must be a string");
  }
  if (raw?.kind !== "ROLL" && raw?.kind !== "PACKET") {
    throw new Error("film: kind must be ROLL or PACKET");
  }
  if (typeof raw?.price !== "string") {
    throw new Error("film: price must be a string");
  }
  if (typeof raw?.density !== "number") {
    throw new Error("film: density must be a number");
  }
  if (typeof raw?.coating?.name !== "string") {
    throw new Error("film: coating.name must be a string");
  }
  const base = {
    id: raw.id,
    name: raw.name,
    kind: raw.kind,
    price: raw.price,
    density: raw.density,
    coating: { name: raw.coating.name },
  };
  if (raw.kind === "PACKET") {
    return { ...base, format: parseFilmFormat(raw, "film") };
  }
  return { ...base, format: null };
}

export function toNamedPrice(raw) {
  if (typeof raw?.id !== "number") {
    throw new Error("named price: id must be a number");
  }
  if (typeof raw?.name !== "string") {
    throw new Error("named price: name must be a string");
  }
  if (typeof raw?.price !== "string") {
    throw new Error("named price: price must be a string");
  }
  return { id: raw.id, name: raw.name, price: raw.price };
}

export function toStartupMachine(raw) {
  return toIdNameStartup(raw, "startup machine");
}

function toList(raw, itemParser, modelName) {
  if (!Array.isArray(raw)) {
    throw new Error(`${modelName}: list must be an array`);
  }
  return raw.map(itemParser);
}

export function toPrinterList(raw) {
  return toList(raw, toPrinter, "printer");
}

export function toLaminatorList(raw) {
  return toList(raw, toLaminator, "laminator");
}

export function toCutterList(raw) {
  return toList(raw, toCutter, "cutter");
}

export function toOperatorList(raw) {
  return toList(raw, toOperator, "operator");
}

export function toSheetList(raw) {
  return toList(raw, toSheet, "sheet");
}

export function toFilmList(raw) {
  return toList(raw, toFilm, "film");
}

export function toNamedPriceList(raw) {
  return toList(raw, toNamedPrice, "named price");
}

export function toStartupMachineList(raw) {
  return toList(raw, toStartupMachine, "startup machine");
}

export function toSpring(raw) {
  if (typeof raw?.id !== "number") {
    throw new Error("spring: id must be a number");
  }
  if (typeof raw?.name !== "string") {
    throw new Error("spring: name must be a string");
  }
  if (raw?.kind !== "BOBBIN" && raw?.kind !== "STRIP") {
    throw new Error("spring: kind must be BOBBIN or STRIP");
  }
  if (typeof raw?.price !== "string") {
    throw new Error("spring: price must be a string");
  }
  if (typeof raw?.diameter !== "number") {
    throw new Error("spring: diameter must be a number");
  }
  const length = raw?.length;
  if (raw.kind === "STRIP" && typeof length !== "number") {
    throw new Error("spring: length must be a number for STRIP");
  }
  return {
    id: raw.id,
    name: raw.name,
    kind: raw.kind,
    price: raw.price,
    diameter: raw.diameter,
    length: raw.kind === "STRIP" ? length : null,
  };
}

export function toSpringList(raw) {
  return toList(raw, toSpring, "spring");
}

const SPRING_KIND_LABELS = {
  BOBBIN: "Бабина",
  STRIP: "Полоска",
};

export function springKindLabel(kind) {
  return SPRING_KIND_LABELS[kind] ?? kind;
}

const FILM_KIND_LABELS = {
  ROLL: "рулонная",
  PACKET: "пакетная",
};

const LAMINATOR_KIND_LABELS = {
  ROLL: "рулонный",
  PACKET: "пакетный",
};

export function filmKindLabel(kind) {
  return FILM_KIND_LABELS[kind] ?? kind;
}

export function laminatorKindLabel(kind) {
  return LAMINATOR_KIND_LABELS[kind] ?? kind;
}

export function toEdgesList(raw) {
  return toList(raw, toEdges, "edges");
}

export function chromaCatalogId(name, cyan, magenta, yellow, black) {
  return `${name}\u241f${cyan}\u241f${magenta}\u241f${yellow}\u241f${black}`;
}

export function toChroma(raw) {
  if (typeof raw?.name !== "string") {
    throw new Error("chroma: name must be a string");
  }
  if (typeof raw?.cyan !== "number") {
    throw new Error("chroma: cyan must be a number");
  }
  if (typeof raw?.magenta !== "number") {
    throw new Error("chroma: magenta must be a number");
  }
  if (typeof raw?.yellow !== "number") {
    throw new Error("chroma: yellow must be a number");
  }
  if (typeof raw?.black !== "number") {
    throw new Error("chroma: black must be a number");
  }
  return {
    id: chromaCatalogId(
      raw.name,
      raw.cyan,
      raw.magenta,
      raw.yellow,
      raw.black,
    ),
    name: raw.name,
    cyan: raw.cyan,
    magenta: raw.magenta,
    yellow: raw.yellow,
    black: raw.black,
  };
}

export function toChromaList(raw) {
  return toList(raw, toChroma, "chroma");
}
