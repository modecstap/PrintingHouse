import {
  toPrinter,
  toLaminator,
  toCutter,
  toOperator,
  toSheet,
  toFilm,
  toChroma,
  toCoating,
  toCoatingList,
  toFormat,
  toFormatList,
  toEdges,
  toPrinterList,
  toNamedPrice,
  toNamedPriceList,
  toStartupMachine,
  toStartupMachineList,
  toSpring,
} from "./catalog-parsers";

describe("toPrinter", () => {
  it("should parse a printer with money strings", () => {
    expect(
      toPrinter({
        id: 1,
        name: "Принтер 1",
        startup: "10",
        cyan: "0.1",
        magenta: "0.2",
        yellow: "0.3",
        black: "0.4",
      }),
    ).toEqual({
      id: 1,
      name: "Принтер 1",
      startup: "10",
      cyan: "0.1",
      magenta: "0.2",
      yellow: "0.3",
      black: "0.4",
    });
  });

  it("should throw when printer id is not a number", () => {
    expect(() => toPrinter({ id: "1", name: "X", startup: "10" })).toThrow(
      "printer: id must be a number",
    );
  });

  it("should throw when printer name is missing", () => {
    expect(() =>
      toPrinter({
        id: 1,
        startup: "10",
        cyan: "1",
        magenta: "2",
        yellow: "3",
        black: "4",
      }),
    ).toThrow("printer: name must be a string");
  });

  it("should throw when id is not a number", () => {
    expect(() =>
      toPrinter({
        id: "1",
        startup: "10",
        cyan: "1",
        magenta: "2",
        yellow: "3",
        black: "4",
      }),
    ).toThrow("printer: id must be a number");
  });
});

describe("toLaminator", () => {
  it("should parse a laminator with kind", () => {
    expect(
      toLaminator({ id: 2, name: "Ламинатор", startup: "5", kind: "ROLL" }),
    ).toEqual({
      id: 2,
      name: "Ламинатор",
      startup: "5",
      kind: "ROLL",
    });
  });

  it("should throw when laminator kind is missing", () => {
    expect(() => toLaminator({ id: 2, name: "Ламинатор", startup: "5" })).toThrow(
      "laminator: kind must be ROLL or PACKET",
    );
  });
});

describe("toCutter", () => {
  it("should parse a cutter", () => {
    expect(toCutter({ id: 8, name: "Резак", max_stack: 40 })).toEqual({
      id: 8,
      name: "Резак",
      max_stack: 40,
    });
  });
});

describe("toOperator", () => {
  it("should parse an operator", () => {
    expect(
      toOperator({ id: 4, name: "№ 4", salary_by_operation: "5" }),
    ).toEqual({
      id: 4,
      name: "№ 4",
      salary_by_operation: "5",
    });
  });
});

describe("toSheet", () => {
  it("should parse paper thickness from API decimal string", () => {
    expect(
      toSheet({
        id: 3,
        paper: {
          name: "Тонкая",
          density: 80,
          thickness: "0.15",
          price_per_kilo: "50",
        },
        format: { name: "A4", width: 210, height: 297 },
      }),
    ).toEqual({
      id: 3,
      paper: {
        name: "Тонкая",
        density: 80,
        thickness: 0.15,
        price_per_kilo: "50",
      },
      format: { name: "A4", height: 297, width: 210 },
    });
  });

  it("should parse fractional paper thickness", () => {
    expect(
      toSheet({
        id: 3,
        paper: {
          name: "Тонкая",
          density: 80,
          thickness: 0.15,
          price_per_kilo: "50",
        },
        format: { name: "A4", width: 210, height: 297 },
      }),
    ).toEqual({
      id: 3,
      paper: {
        name: "Тонкая",
        density: 80,
        thickness: 0.15,
        price_per_kilo: "50",
      },
      format: { name: "A4", height: 297, width: 210 },
    });
  });

  it("should parse a sheet with paper and format", () => {
    expect(
      toSheet({
        id: 2,
        paper: {
          name: "Мелованная",
          density: 150,
          thickness: 1,
          price_per_kilo: "80.50",
        },
        format: { name: "SRA3", width: 320, height: 450 },
      }),
    ).toEqual({
      id: 2,
      paper: {
        name: "Мелованная",
        density: 150,
        thickness: 1,
        price_per_kilo: "80.50",
      },
      format: { name: "SRA3", height: 450, width: 320 },
    });
  });

  it("should return paper and format with height before width in object", () => {
    expect(
      toSheet({
        id: 2,
        paper: {
          name: "Мелованная",
          density: 300,
          thickness: 1,
          price_per_kilo: "120.50",
        },
        format: {
          name: "A4",
          height: 297,
          width: 210,
        },
      }),
    ).toEqual({
      id: 2,
      paper: {
        name: "Мелованная",
        density: 300,
        thickness: 1,
        price_per_kilo: "120.50",
      },
      format: {
        name: "A4",
        height: 297,
        width: 210,
      },
    });
  });

  it("should throw when format.name is missing", () => {
    expect(() =>
      toSheet({
        id: 1,
        paper: {
          name: "X",
          density: 1,
          thickness: 1,
          price_per_kilo: "1",
        },
        format: { height: 1, width: 1 },
      }),
    ).toThrow("sheet: format.name must be a string");
  });
});

describe("toEdges", () => {
  it("should parse edges row with synthetic id", () => {
    expect(toEdges({ name: "std", bleeds: 2, spacing: 5 })).toEqual({
      id: "std\u241f2\u241f5",
      name: "std",
      bleeds: 2,
      spacing: 5,
    });
  });
});

describe("toFormat", () => {
  it("should parse a format row without server id", () => {
    expect(toFormat({ name: "SRA3", height: 450, width: 320 })).toEqual({
      id: "SRA3\u241f450\u241f320",
      name: "SRA3",
      height: 450,
      width: 320,
    });
  });
});

describe("toFormatList", () => {
  it("should omit formats without a name", () => {
    expect(
      toFormatList([
        { name: "A4", height: 297, width: 210 },
        { name: "", height: 100, width: 200 },
        { name: "   ", height: 50, width: 50 },
      ]),
    ).toEqual([
      {
        id: "A4\u241f297\u241f210",
        name: "A4",
        height: 297,
        width: 210,
      },
    ]);
  });
});

describe("toCoating", () => {
  it("should parse a coating row with synthetic id equal to name", () => {
    expect(toCoating({ name: "Матовая" })).toEqual({
      id: "Матовая",
      name: "Матовая",
    });
  });

  it("should throw when coating name is not a string", () => {
    expect(() => toCoating({ name: 1 })).toThrow("coating: name must be a string");
    expect(() => toCoating({})).toThrow("coating: name must be a string");
  });
});

describe("toCoatingList", () => {
  it("should parse a list of coatings", () => {
    expect(
      toCoatingList([{ name: "Матовая" }, { name: "Глянцевая" }]),
    ).toEqual([
      { id: "Матовая", name: "Матовая" },
      { id: "Глянцевая", name: "Глянцевая" },
    ]);
  });
});

describe("toChroma", () => {
  it("should parse chroma row with synthetic id", () => {
    expect(
      toChroma({
        name: "4+0",
        cyan: 100,
        magenta: 100,
        yellow: 100,
        black: 100,
      }),
    ).toEqual({
      id: "4+0\u241f100\u241f100\u241f100\u241f100",
      name: "4+0",
      cyan: 100,
      magenta: 100,
      yellow: 100,
      black: 100,
    });
  });
});

describe("toFilm", () => {
  it("should parse a roll film without format", () => {
    expect(
      toFilm({
        id: 2,
        name: "Глянец",
        kind: "ROLL",
        price: "3",
        density: 25,
        coating: { name: "Матовая" },
      }),
    ).toEqual({
      id: 2,
      name: "Глянец",
      kind: "ROLL",
      price: "3",
      density: 25,
      coating: { name: "Матовая" },
      format: null,
    });
  });

  it("should parse a packet film with format", () => {
    expect(
      toFilm({
        id: 3,
        name: "Пакет",
        kind: "PACKET",
        price: "50",
        density: 75,
        coating: { name: "Глянцевая" },
        format: { name: "A4", width: 210, height: 297 },
      }),
    ).toEqual({
      id: 3,
      name: "Пакет",
      kind: "PACKET",
      price: "50",
      density: 75,
      coating: { name: "Глянцевая" },
      format: { name: "A4", width: 210, height: 297 },
    });
  });

  it("should throw when packet film has no format", () => {
    expect(() =>
      toFilm({
        id: 1,
        name: "X",
        kind: "PACKET",
        price: "1",
        density: 10,
        coating: { name: "Матовая" },
      }),
    ).toThrow("film: format must be an object for PACKET");
  });

  it("should require coating object with string name", () => {
    expect(() =>
      toFilm({
        id: 1,
        name: "X",
        kind: "ROLL",
        price: "1",
        density: 10,
      }),
    ).toThrow("film: coating.name must be a string");
    expect(() =>
      toFilm({
        id: 1,
        name: "X",
        kind: "ROLL",
        price: "1",
        density: 10,
        coating: {},
      }),
    ).toThrow("film: coating.name must be a string");
  });
});

describe("toPrinterList", () => {
  it("should throw when payload is not an array", () => {
    expect(() => toPrinterList({})).toThrow("printer: list must be an array");
  });
});

describe("toNamedPrice", () => {
  it("should parse id, name, and price as strings", () => {
    expect(toNamedPrice({ id: 0, name: "Скоба 24/6", price: "1.50" })).toEqual({
      id: 0,
      name: "Скоба 24/6",
      price: "1.50",
    });
  });
});

describe("toNamedPriceList", () => {
  it("should parse a list of named price rows", () => {
    expect(
      toNamedPriceList([{ id: 1, name: "Клей", price: "100" }]),
    ).toEqual([{ id: 1, name: "Клей", price: "100" }]);
  });
});

describe("toSpring", () => {
  it("should parse a bobbin spring with diameter", () => {
    expect(
      toSpring({ id: 1, name: "Бабина 9", kind: "BOBBIN", price: "100", diameter: 9 }),
    ).toEqual({
      id: 1,
      name: "Бабина 9",
      kind: "BOBBIN",
      price: "100",
      diameter: 9,
      length: null,
    });
  });

  it("should parse a strip spring with diameter and length", () => {
    expect(
      toSpring({
        id: 2,
        name: "Полоска",
        kind: "STRIP",
        price: "50",
        diameter: 12,
        length: 300,
      }),
    ).toEqual({
      id: 2,
      name: "Полоска",
      kind: "STRIP",
      price: "50",
      diameter: 12,
      length: 300,
    });
  });

  it("should throw when diameter is not a number", () => {
    expect(() =>
      toSpring({ id: 1, name: "X", kind: "BOBBIN", price: "1" }),
    ).toThrow("spring: diameter must be a number");
  });
});

describe("toStartupMachine", () => {
  it("should parse id, name, and startup", () => {
    expect(
      toStartupMachine({ id: 2, name: "Скобосшиватель", startup: "10" }),
    ).toEqual({
      id: 2,
      name: "Скобосшиватель",
      startup: "10",
    });
  });
});

describe("toStartupMachineList", () => {
  it("should parse a list of startup machines", () => {
    expect(
      toStartupMachineList([
        { id: 0, name: "Брошюровщик", startup: "5.00" },
      ]),
    ).toEqual([{ id: 0, name: "Брошюровщик", startup: "5.00" }]);
  });
});
