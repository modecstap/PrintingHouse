import {
  filmKindLabel,
  laminatorKindLabel,
  springKindLabel,
} from "../../lib/catalog-parsers";
import { coerceJsonInt } from "../../lib/coerce-json-int";
import { normalizeDecimalInputForApi } from "../../lib/parse-decimal-input";
import { formatMoney } from "../../lib/format-money";
import { formatThicknessMm } from "../../lib/format-thickness-mm";
import { CATALOGS } from "../../lib/catalog-api";
import { toJsonDecimal } from "./models/catalog";

const MONEY = { inputMode: "decimal" };
const INT = { inputType: "number" };
const THICKNESS_MM = { inputType: "number", step: "0.01" };

function moneyPayload(value) {
  return normalizeDecimalInputForApi(value);
}

function registryForKey(key) {
  const entry = CATALOGS.find((catalog) => catalog.key === key);
  if (!entry) {
    throw new Error(`Нет каталога с ключом: ${key}`);
  }
  return entry;
}

function pathsFromRegistry(key) {
  const { path, parseList } = registryForKey(key);
  return {
    path,
    listPath: path,
    parseList,
    itemPath(id) {
      return `${path}/${id}`;
    },
  };
}

function startupCatalog({ key, title }) {
  return {
    key,
    title,
    ...pathsFromRegistry(key),
    putBodyIncludesId: true,
    canReplace: true,
    columns: [
      { header: "Номер", render: (row) => row.id },
      { header: "Название", render: (row) => row.name },
      { header: "Запуск", render: (row) => formatMoney(row.startup) },
    ],
    fields: [
      { name: "name", label: "Название" },
      { name: "startup", label: "Запуск", ...MONEY },
    ],
    emptyForm: { name: "", startup: "" },
    formFromRow(row) {
      return {
        name: row.name,
        startup: row.startup,
      };
    },
    toPayload(form) {
      return {
        name: form.name.trim(),
        startup: moneyPayload(form.startup),
      };
    },
  };
}

function namedPriceCatalog({ key, title }) {
  return {
    key,
    title,
    ...pathsFromRegistry(key),
    canReplace: true,
    columns: [
      { header: "Номер", render: (row) => row.id },
      { header: "Название", render: (row) => row.name },
      { header: "Цена", render: (row) => formatMoney(row.price) },
    ],
    fields: [
      { name: "name", label: "Название" },
      { name: "price", label: "Цена", ...MONEY },
    ],
    emptyForm: { name: "", price: "" },
    formFromRow(row) {
      return {
        name: row.name,
        price: row.price,
      };
    },
    toPayload(form) {
      return {
        name: form.name.trim(),
        price: moneyPayload(form.price),
      };
    },
  };
}

function staffCatalog({ key, title }) {
  return {
    key,
    title,
    ...pathsFromRegistry(key),
    putBodyIncludesId: true,
    canReplace: true,
    columns: [
      { header: "Номер", render: (row) => row.id },
      { header: "Название", render: (row) => row.name },
      {
        header: "Зарплата",
        render: (row) => formatMoney(row.salary_by_operation),
      },
    ],
    fields: [
      { name: "name", label: "Название" },
      { name: "salary_by_operation", label: "Зарплата", ...MONEY },
    ],
    emptyForm: { name: "", salary_by_operation: "" },
    formFromRow(row) {
      return {
        name: row.name,
        salary_by_operation: row.salary_by_operation,
      };
    },
    toPayload(form) {
      return {
        name: form.name.trim(),
        salary_by_operation: moneyPayload(form.salary_by_operation),
      };
    },
  };
}

const PRINTERS = {
  key: "printers",
  title: "Принтеры",
  ...pathsFromRegistry("printers"),
  putBodyIncludesId: true,
  canReplace: true,
  columns: [
    { header: "Номер", render: (row) => row.id },
    { header: "Название", render: (row) => row.name },
    { header: "Запуск", render: (row) => formatMoney(row.startup) },
    { header: "C", render: (row) => formatMoney(row.cyan) },
    { header: "M", render: (row) => formatMoney(row.magenta) },
    { header: "Y", render: (row) => formatMoney(row.yellow) },
    { header: "K", render: (row) => formatMoney(row.black) },
  ],
  fields: [
    { name: "name", label: "Название" },
    { name: "startup", label: "Запуск", ...MONEY },
    { name: "cyan", label: "C", ...MONEY },
    { name: "magenta", label: "M", ...MONEY },
    { name: "yellow", label: "Y", ...MONEY },
    { name: "black", label: "K", ...MONEY },
  ],
  emptyForm: {
    name: "",
    startup: "",
    cyan: "",
    magenta: "",
    yellow: "",
    black: "",
  },
  formFromRow(row) {
    return {
      name: row.name,
      startup: row.startup,
      cyan: row.cyan,
      magenta: row.magenta,
      yellow: row.yellow,
      black: row.black,
    };
  },
  toPayload(form) {
    return {
      name: form.name.trim(),
      startup: moneyPayload(form.startup),
      cyan: moneyPayload(form.cyan),
      magenta: moneyPayload(form.magenta),
      yellow: moneyPayload(form.yellow),
      black: moneyPayload(form.black),
    };
  },
};

const LAMINATORS = {
  key: "laminators",
  title: "Ламинаторы",
  ...pathsFromRegistry("laminators"),
  putBodyIncludesId: true,
  canReplace: true,
  columns: [
    { header: "Номер", render: (row) => row.id },
    { header: "Название", render: (row) => row.name },
    {
      header: "Тип",
      render: (row) => laminatorKindLabel(row.kind),
    },
    { header: "Запуск", render: (row) => formatMoney(row.startup) },
  ],
  fields: [
    { name: "name", label: "Название" },
    {
      name: "kind",
      label: "Тип",
      inputType: "select",
      options: [
        { value: "ROLL", label: laminatorKindLabel("ROLL") },
        { value: "PACKET", label: laminatorKindLabel("PACKET") },
      ],
    },
    { name: "startup", label: "Запуск", ...MONEY },
  ],
  emptyForm: { name: "", kind: "ROLL", startup: "" },
  formFromRow(row) {
    return {
      name: row.name,
      kind: row.kind,
      startup: row.startup,
    };
  },
  toPayload(form) {
    return {
      name: form.name.trim(),
      kind: form.kind,
      startup: moneyPayload(form.startup),
    };
  },
};

const CUTTERS = {
  key: "cutters",
  title: "Резаки",
  ...pathsFromRegistry("cutters"),
  putBodyIncludesId: true,
  canReplace: true,
  columns: [
    { header: "Номер", render: (row) => row.id },
    { header: "Название", render: (row) => row.name },
    { header: "Стопа", render: (row) => row.max_stack },
  ],
  fields: [
    { name: "name", label: "Название" },
    { name: "max_stack", label: "Стопа", ...INT },
  ],
  emptyForm: { name: "", max_stack: "" },
  formFromRow(row) {
    return {
      name: row.name,
      max_stack: String(row.max_stack),
    };
  },
  toPayload(form) {
    return {
      name: form.name.trim(),
      max_stack: coerceJsonInt(form.max_stack),
    };
  },
};

const SHEETS = {
  key: "sheets",
  title: "Листы",
  ...pathsFromRegistry("sheets"),
  canReplace: true,
  columns: [
    { header: "Номер", render: (row) => row.id },
    { header: "Плотность", render: (row) => row.paper.density },
    { header: "Бумага", render: (row) => row.paper.name },
    { header: "Толщина", render: (row) => formatThicknessMm(row.paper.thickness) },
    {
      header: "Цена за кг",
      render: (row) => formatMoney(row.paper.price_per_kilo),
    },
    { header: "Формат листа", render: (row) => row.format.name },
    { header: "Ширина", render: (row) => row.format.width },
    { header: "Высота", render: (row) => row.format.height },
  ],
  fields: [
    {
      legend: "Бумага",
      fields: [
        { name: "paper_density", label: "Плотность", ...INT },
        { name: "paper_name", label: "Название" },
        { name: "paper_thickness", label: "Толщина", ...THICKNESS_MM },
        { name: "paper_price_per_kilo", label: "Цена за кг", ...MONEY },
      ],
    },
    {
      legend: "Формат листа",
      fields: [
        { name: "format_name", label: "Название" },
        { name: "format_width", label: "Ширина", ...INT },
        { name: "format_height", label: "Высота", ...INT },
      ],
    },
  ],
  emptyForm: {
    paper_name: "",
    paper_density: "",
    paper_thickness: "",
    paper_price_per_kilo: "",
    format_name: "",
    format_width: "",
    format_height: "",
  },
  formFromRow(row) {
    return {
      paper_name: row.paper.name,
      paper_density: String(row.paper.density),
      paper_thickness: String(row.paper.thickness),
      paper_price_per_kilo: row.paper.price_per_kilo,
      format_name: row.format.name,
      format_width: String(row.format.width),
      format_height: String(row.format.height),
    };
  },
  toPayload(form) {
    return {
      paper: {
        name: form.paper_name.trim(),
        density: coerceJsonInt(form.paper_density),
        thickness: toJsonDecimal(form.paper_thickness),
        price_per_kilo: moneyPayload(form.paper_price_per_kilo),
      },
      format: {
        name: form.format_name.trim(),
        height: coerceJsonInt(form.format_height),
        width: coerceJsonInt(form.format_width),
      },
    };
  },
};

const FILMS = {
  key: "films",
  title: "Плёнки",
  ...pathsFromRegistry("films"),
  canReplace: true,
  columns: [
    { header: "Номер", render: (row) => row.id },
    { header: "Название", render: (row) => row.name },
    {
      header: "Тип",
      render: (row) => filmKindLabel(row.kind),
    },
    {
      header: "Покрытие",
      render: (row) => row.coating.name,
    },
    { header: "Цена", render: (row) => formatMoney(row.price) },
    { header: "Плотность", render: (row) => row.density },
  ],
  fields: [
    { name: "name", label: "Название" },
    {
      name: "kind",
      label: "Тип",
      inputType: "select",
      options: [
        { value: "ROLL", label: filmKindLabel("ROLL") },
        { value: "PACKET", label: filmKindLabel("PACKET") },
      ],
    },
    {
      name: "coating",
      label: "Покрытие",
      inputType: "select",
      optionsFrom: { catalog: "coatings", value: "name", label: "name" },
      emptyOptionLabel: "—",
    },
    { name: "price", label: "Цена", ...MONEY },
    { name: "density", label: "Плотность", ...INT },
    {
      legend: "Формат",
      visibleWhen: { field: "kind", equals: "PACKET" },
      fields: [
        { name: "format_name", label: "Название" },
        { name: "format_width", label: "Ширина", ...INT },
        { name: "format_height", label: "Высота", ...INT },
      ],
    },
  ],
  emptyForm: {
    name: "",
    kind: "ROLL",
    coating: "",
    price: "",
    density: "",
    format_name: "",
    format_width: "",
    format_height: "",
  },
  formFromRow(row) {
    return {
      name: row.name,
      kind: row.kind,
      coating: row.coating.name,
      price: row.price,
      density: String(row.density),
      format_name: row.format?.name ?? "",
      format_width:
        row.format?.width != null ? String(row.format.width) : "",
      format_height:
        row.format?.height != null ? String(row.format.height) : "",
    };
  },
  toPayload(form) {
    const base = {
      name: form.name.trim(),
      kind: form.kind,
      coating: { name: form.coating },
      price: moneyPayload(form.price),
      density: coerceJsonInt(form.density),
    };
    if (form.kind === "PACKET") {
      return {
        ...base,
        format: {
          name: form.format_name.trim(),
          width: coerceJsonInt(form.format_width),
          height: coerceJsonInt(form.format_height),
        },
      };
    }
    return base;
  },
};

const STAPLES = namedPriceCatalog({ key: "staples", title: "Скобы" });
const GLUES = namedPriceCatalog({ key: "glues", title: "Клей" });

const SPRINGS = {
  key: "springs",
  title: "Пружины",
  ...pathsFromRegistry("springs"),
  canReplace: true,
  columns: [
    { header: "Номер", render: (row) => row.id },
    { header: "Название", render: (row) => row.name },
    {
      header: "Вид",
      render: (row) => springKindLabel(row.kind),
    },
    { header: "Цена", render: (row) => formatMoney(row.price) },
    { header: "Диаметр", render: (row) => row.diameter },
    {
      header: "Длина",
      render: (row) => (row.kind === "BOBBIN" ? "" : row.length),
    },
  ],
  fields: [
    { name: "name", label: "Название" },
    {
      name: "kind",
      label: "Вид",
      inputType: "select",
      options: [
        { value: "BOBBIN", label: springKindLabel("BOBBIN") },
        { value: "STRIP", label: springKindLabel("STRIP") },
      ],
    },
    { name: "price", label: "Цена", ...MONEY },
    { name: "diameter", label: "Диаметр", ...INT },
    {
      name: "length",
      label: "Длина",
      ...INT,
      visibleWhen: { field: "kind", equals: "STRIP" },
    },
  ],
  emptyForm: { name: "", kind: "BOBBIN", price: "", diameter: "", length: "" },
  formFromRow(row) {
    return {
      name: row.name,
      kind: row.kind,
      price: row.price,
      diameter: row.diameter != null ? String(row.diameter) : "",
      length: row.length != null ? String(row.length) : "",
    };
  },
  toPayload(form) {
    const base = {
      name: form.name.trim(),
      kind: form.kind,
      price: moneyPayload(form.price),
      diameter: coerceJsonInt(form.diameter),
    };
    if (form.kind === "STRIP") {
      return { ...base, length: coerceJsonInt(form.length) };
    }
    return base;
  },
};

const STAPLE_BINDERS = startupCatalog({
  key: "stapleBinders",
  title: "Степлер",
});
const GLUE_BINDERS = startupCatalog({
  key: "glueBinders",
  title: "КБС",
});
const SPIRAL_BINDERS = startupCatalog({
  key: "spiralBinders",
  title: "Брошюровщик",
});

export const EQUIPMENT_CATALOGS = [
  PRINTERS,
  LAMINATORS,
  CUTTERS,
  STAPLE_BINDERS,
  GLUE_BINDERS,
  SPIRAL_BINDERS,
];

export const STAFF_CATALOGS = [
  staffCatalog({ key: "pressOperators", title: "Печатники" }),
  staffCatalog({ key: "laminatorOperators", title: "Ламинация" }),
  staffCatalog({ key: "cutterOperators", title: "Рез" }),
  staffCatalog({ key: "dieCutOperators", title: "Высечка" }),
  staffCatalog({ key: "stapleOperators", title: "Степлер" }),
  staffCatalog({ key: "glueOperators", title: "КБС" }),
  staffCatalog({ key: "spiralOperators", title: "Брошюровщик" }),
];

const CHROMA = {
  key: "chroma",
  title: "Цветность",
  ...pathsFromRegistry("chroma"),
  canReplace: false,
  deleteWithBody: true,
  columns: [
    { header: "Название", render: (row) => row.name },
    { header: "C", render: (row) => row.cyan },
    { header: "M", render: (row) => row.magenta },
    { header: "Y", render: (row) => row.yellow },
    { header: "K", render: (row) => row.black },
  ],
  fields: [
    { name: "name", label: "Название" },
    { name: "cyan", label: "C", ...INT },
    { name: "magenta", label: "M", ...INT },
    { name: "yellow", label: "Y", ...INT },
    { name: "black", label: "K", ...INT },
  ],
  emptyForm: {
    name: "",
    cyan: "",
    magenta: "",
    yellow: "",
    black: "",
  },
  formFromRow(row) {
    return {
      name: row.name,
      cyan: String(row.cyan),
      magenta: String(row.magenta),
      yellow: String(row.yellow),
      black: String(row.black),
    };
  },
  toPayload(form) {
    return {
      name: form.name.trim(),
      cyan: coerceJsonInt(form.cyan),
      magenta: coerceJsonInt(form.magenta),
      yellow: coerceJsonInt(form.yellow),
      black: coerceJsonInt(form.black),
    };
  },
  toDeleteBody(row) {
    return {
      name: row.name,
      cyan: row.cyan,
      magenta: row.magenta,
      yellow: row.yellow,
      black: row.black,
    };
  },
};

const FORMATS = {
  key: "formats",
  title: "Форматы",
  ...pathsFromRegistry("formats"),
  canReplace: false,
  deleteWithBody: true,
  columns: [
    { header: "Название", render: (row) => row.name },
    { header: "Ширина", render: (row) => row.width },
    { header: "Высота", render: (row) => row.height },
  ],
  fields: [
    { name: "name", label: "Название" },
    { name: "width", label: "Ширина", ...INT },
    { name: "height", label: "Высота", ...INT },
  ],
  emptyForm: { name: "", width: "", height: "" },
  formFromRow(row) {
    return {
      name: row.name,
      width: String(row.width),
      height: String(row.height),
    };
  },
  toPayload(form) {
    return {
      name: form.name.trim(),
      height: coerceJsonInt(form.height),
      width: coerceJsonInt(form.width),
    };
  },
  toDeleteBody(row) {
    return {
      name: row.name,
      height: row.height,
      width: row.width,
    };
  },
};

const COATINGS = {
  key: "coatings",
  title: "Покрытия",
  ...pathsFromRegistry("coatings"),
  canReplace: false,
  deleteWithBody: true,
  columns: [{ header: "Название", render: (row) => row.name }],
  fields: [{ name: "name", label: "Название" }],
  emptyForm: { name: "" },
  formFromRow(row) {
    return { name: row.name };
  },
  toPayload(form) {
    return { name: form.name.trim() };
  },
  toDeleteBody(row) {
    return { name: row.name };
  },
};

const EDGES = {
  key: "edges",
  title: "Края",
  ...pathsFromRegistry("edges"),
  canReplace: false,
  deleteWithBody: true,
  columns: [
    { header: "Название", render: (row) => row.name },
    { header: "Вылеты", render: (row) => row.bleeds },
    { header: "Поля", render: (row) => row.spacing },
  ],
  fields: [
    { name: "name", label: "Название" },
    { name: "bleeds", label: "Вылеты", ...INT },
    { name: "spacing", label: "Поля", ...INT },
  ],
  emptyForm: { name: "", bleeds: "", spacing: "" },
  formFromRow(row) {
    return {
      name: row.name,
      bleeds: String(row.bleeds),
      spacing: String(row.spacing),
    };
  },
  toPayload(form) {
    return {
      name: form.name.trim(),
      bleeds: coerceJsonInt(form.bleeds),
      spacing: coerceJsonInt(form.spacing),
    };
  },
  toDeleteBody(row) {
    return {
      name: row.name,
      bleeds: row.bleeds,
      spacing: row.spacing,
    };
  },
};

export const VALUE_CATALOGS = [FORMATS, EDGES, CHROMA, COATINGS];

export const MATERIAL_CATALOGS = [SHEETS, FILMS, STAPLES, GLUES, SPRINGS];