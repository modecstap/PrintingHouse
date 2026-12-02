import { springKindLabel } from "../../lib/catalog-parsers";
import { coerceJsonInt } from "../../lib/coerce-json-int";
import { formatMoney } from "../../lib/format-money";
import { formatThicknessMm } from "../../lib/format-thickness-mm";
import {
  toChromaList,
  toCutterList,
  toEdgesList,
  toFormatList,
  toFilmList,
  toJsonDecimal,
  toLaminatorList,
  toNamedPriceList,
  toOperatorList,
  toPrinterList,
  toSheetList,
  toSpringList,
  toStartupMachineList,
} from "./models/catalog";

const MONEY = { inputMode: "decimal" };
const INT = { inputType: "number" };
const THICKNESS_MM = { inputType: "number", step: "0.01" };

function staffCatalog({ key, title, listPath }) {
  const itemPath = (id) => `${listPath}/${id}`;
  return {
    key,
    title,
    listPath,
    itemPath,
    parseList: toOperatorList,
    clientId: false,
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
        salary_by_operation: form.salary_by_operation.trim(),
      };
    },
  };
}

const PRINTERS = {
  key: "printers",
  title: "Принтеры",
  listPath: "/api/equipment/printers",
  itemPath(id) {
    return `/api/equipment/printers/${id}`;
  },
  parseList: toPrinterList,
  clientId: false,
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
      startup: form.startup.trim(),
      cyan: form.cyan.trim(),
      magenta: form.magenta.trim(),
      yellow: form.yellow.trim(),
      black: form.black.trim(),
    };
  },
};

const LAMINATORS = {
  key: "laminators",
  title: "Ламинаторы",
  listPath: "/api/equipment/laminators",
  itemPath(id) {
    return `/api/equipment/laminators/${id}`;
  },
  parseList: toLaminatorList,
  clientId: false,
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
      startup: form.startup.trim(),
    };
  },
};

const CUTTERS = {
  key: "cutters",
  title: "Резаки",
  listPath: "/api/equipment/cutters",
  itemPath(id) {
    return `/api/equipment/cutters/${id}`;
  },
  parseList: toCutterList,
  clientId: false,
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
  listPath: "/api/materials/sheets",
  itemPath(id) {
    return `/api/materials/sheets/${id}`;
  },
  parseList: toSheetList,
  clientId: false,
  canReplace: true,
  columns: [
    { header: "Номер", render: (row) => row.id },
    { header: "Плотность", render: (row) => row.paper.density },
    { header: "Название", render: (row) => row.paper.name },
    { header: "Толщина", render: (row) => formatThicknessMm(row.paper.thickness) },
    {
      header: "Цена за кг",
      render: (row) => formatMoney(row.paper.price_per_kilo),
    },
    { header: "Название", render: (row) => row.format.name },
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
        price_per_kilo: form.paper_price_per_kilo.trim(),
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
  listPath: "/api/materials/films",
  itemPath(id) {
    return `/api/materials/films/${id}`;
  },
  parseList: toFilmList,
  clientId: false,
  canReplace: true,
  columns: [
    { header: "Номер", render: (row) => row.id },
    { header: "Название", render: (row) => row.name },
    { header: "Цена", render: (row) => formatMoney(row.price) },
    { header: "Плотность", render: (row) => row.density },
  ],
  fields: [
    { name: "name", label: "Название" },
    { name: "price", label: "Цена", ...MONEY },
    { name: "density", label: "Плотность", ...INT },
  ],
  emptyForm: { name: "", price: "", density: "" },
  formFromRow(row) {
    return {
      name: row.name,
      price: row.price,
      density: String(row.density),
    };
  },
  toPayload(form) {
    return {
      name: form.name.trim(),
      price: form.price.trim(),
      density: coerceJsonInt(form.density),
    };
  },
};

const STAPLES = {
  key: "staples",
  title: "Скобы",
  listPath: "/api/materials/staples",
  itemPath(id) {
    return `/api/materials/staples/${id}`;
  },
  parseList: toNamedPriceList,
  clientId: false,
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
      price: form.price.trim(),
    };
  },
};

const GLUES = {
  key: "glues",
  title: "Клей",
  listPath: "/api/materials/glues",
  itemPath(id) {
    return `/api/materials/glues/${id}`;
  },
  parseList: toNamedPriceList,
  clientId: false,
  canReplace: true,
  columns: [
    { header: "Номер", render: (row) => row.id },
    { header: "Название", render: (row) => row.name },
    {
      header: "Цена",
      render: (row) => formatMoney(row.price),
    },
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
      price: form.price.trim(),
    };
  },
};

const SPRINGS = {
  key: "springs",
  title: "Пружины",
  listPath: "/api/materials/springs",
  itemPath(id) {
    return `/api/materials/springs/${id}`;
  },
  parseList: toSpringList,
  clientId: false,
  canReplace: true,
  columns: [
    { header: "Номер", render: (row) => row.id },
    { header: "Название", render: (row) => row.name },
    {
      header: "Вид",
      render: (row) => springKindLabel(row.kind),
    },
    { header: "Цена", render: (row) => formatMoney(row.price) },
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
    {
      name: "length",
      label: "Длина",
      ...INT,
      visibleWhen: { field: "kind", equals: "STRIP" },
    },
  ],
  emptyForm: { name: "", kind: "BOBBIN", price: "", length: "" },
  formFromRow(row) {
    return {
      name: row.name,
      kind: row.kind,
      price: row.price,
      length: row.length != null ? String(row.length) : "",
    };
  },
  toPayload(form) {
    const base = {
      name: form.name.trim(),
      kind: form.kind,
      price: form.price.trim(),
    };
    if (form.kind === "STRIP") {
      return { ...base, length: coerceJsonInt(form.length) };
    }
    return base;
  },
};

const STAPLE_BINDERS = {
  key: "staple-binders",
  title: "Скоба",
  listPath: "/api/equipment/staple-binders",
  itemPath(id) {
    return `/api/equipment/staple-binders/${id}`;
  },
  parseList: toStartupMachineList,
  clientId: false,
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
      startup: form.startup.trim(),
    };
  },
};

const GLUE_BINDERS = {
  key: "glue-binders",
  title: "Клей",
  listPath: "/api/equipment/glue-binders",
  itemPath(id) {
    return `/api/equipment/glue-binders/${id}`;
  },
  parseList: toStartupMachineList,
  clientId: false,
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
      startup: form.startup.trim(),
    };
  },
};

const SPIRAL_BINDERS = {
  key: "spiral-binders",
  title: "Пружина",
  listPath: "/api/equipment/spiral-binders",
  itemPath(id) {
    return `/api/equipment/spiral-binders/${id}`;
  },
  parseList: toStartupMachineList,
  clientId: false,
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
      startup: form.startup.trim(),
    };
  },
};

export const EQUIPMENT_CATALOGS = [
  PRINTERS,
  LAMINATORS,
  CUTTERS,
  STAPLE_BINDERS,
  GLUE_BINDERS,
  SPIRAL_BINDERS,
];

export const STAFF_CATALOGS = [
  staffCatalog({
    key: "press-operators",
    title: "Печатники",
    listPath: "/api/staff/press-operators",
  }),
  staffCatalog({
    key: "laminator-operators",
    title: "Ламинация",
    listPath: "/api/staff/laminator-operators",
  }),
  staffCatalog({
    key: "cutter-operators",
    title: "Рез",
    listPath: "/api/staff/cutter-operators",
  }),
  staffCatalog({
    key: "die-cut-operators",
    title: "Высечка",
    listPath: "/api/staff/die-cut-operators",
  }),
  staffCatalog({
    key: "staple-operators",
    title: "Скоба",
    listPath: "/api/staff/staple-operators",
  }),
  staffCatalog({
    key: "glue-operators",
    title: "Клей",
    listPath: "/api/staff/glue-operators",
  }),
  staffCatalog({
    key: "spiral-operators",
    title: "Пружина",
    listPath: "/api/staff/spiral-operators",
  }),
];

const CHROMA = {
  key: "chroma",
  title: "Цветность",
  listPath: "/api/chroma",
  parseList: toChromaList,
  clientId: false,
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
  listPath: "/api/formats",
  parseList: toFormatList,
  clientId: false,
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

const EDGES = {
  key: "edges",
  title: "Края",
  listPath: "/api/edges",
  parseList: toEdgesList,
  clientId: false,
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

export const VALUE_CATALOGS = [FORMATS, EDGES, CHROMA];

export const MATERIAL_CATALOGS = [SHEETS, FILMS, STAPLES, GLUES, SPRINGS];
