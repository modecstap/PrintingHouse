import { applyCatalogDefaultsToForm } from "./apply-catalogs";
import { emptyBinding, emptyCalculatorForm } from "./form";

describe("applyCatalogDefaultsToForm", () => {
  it("should pick the first catalog entry for empty dropdown fields", () => {
    const form = emptyCalculatorForm();
    const catalogs = {
      printers: [{ id: 7, name: "Принтер 7", startup: "0", cyan: "0", magenta: "0", yellow: "0", black: "0" }],
      pressOperators: [{ id: 3, name: "Оператор 3" }],
      laminators: [],
      cutters: [{ id: 8, name: "Резак 8", max_stack: 10 }],
      laminatorOperators: [],
      cutterOperators: [{ id: 9, name: "Рез 9" }],
      dieCutOperators: [],
      sheets: [{ id: 2, paper: { name: "A", density: 1, thickness: 1, price_per_kilo: "1" }, format: null }],
      films: [],
      edges: [
        { id: "std\u241f2\u241f3", name: "std", bleeds: 2, spacing: 3 },
      ],
      formats: [{ id: "A4\u241f297\u241f210", name: "A4", height: 297, width: 210 }],
      chroma: [
        {
          id: "4+4\u241f200\u241f200\u241f200\u241f200",
          name: "4+4",
          cyan: 200,
          magenta: 200,
          yellow: 200,
          black: 200,
        },
      ],
    };
    const next = applyCatalogDefaultsToForm(form, catalogs);
    expect(next.blocks[0].pressSheet.id).toBe("");
    expect(next.blocks[0].paperType).toBe("");
    expect(next.blocks[0].paperDensity).toBe("");
    expect(next.blocks[0].targetManual).toBe(false);
    expect(next.blocks[0].target.name).toBe("A4");
    expect(next.blocks[0].target.width).toBe("210");
    expect(next.blocks[0].target.height).toBe("297");
    expect(next.blocks[0].edgesManual).toBe(false);
    expect(next.blocks[0].edgesName).toBe("std");
    expect(next.blocks[0].bleeds).toBe("2");
    expect(next.blocks[0].spacing).toBe("3");
    expect(next.blocks[0].chromaName).toBe("4+4");
    expect(next.blocks[0].chromaManual).toBe(false);
    expect(next.blocks[0].print.printerId).toBe("7");
    expect(next.blocks[0].print.operatorId).toBe("3");
    expect(next.blocks[0].cut.cutterId).toBe("8");
    expect(next.blocks[0].cut.operatorId).toBe("9");
  });

  it("should default to first compatible roll film at ONE_ZERO when catalogs list packet first", () => {
    const form = {
      ...emptyCalculatorForm(),
      blocks: [
        {
          ...emptyCalculatorForm().blocks[0],
          lamination: "ONE_ZERO",
          filmId: "",
        },
      ],
    };
    const catalogsWithPacketFirst = {
      printers: [{ id: 1, name: "P" }],
      pressOperators: [{ id: 2, name: "O" }],
      laminators: [
        { id: 20, kind: "ROLL", name: "roll lam" },
        { id: 21, kind: "PACKET", name: "packet lam" },
      ],
      laminatorOperators: [{ id: 22, name: "LO" }],
      cutters: [{ id: 8, name: "Резак 8", max_stack: 10 }],
      cutterOperators: [{ id: 9, name: "Рез 9" }],
      dieCutOperators: [],
      sheets: [],
      films: [
        {
          id: 30,
          kind: "PACKET",
          name: "pkt",
          coating: { name: "Матовая" },
          density: 80,
          format: { name: "A3", width: 320, height: 450 },
        },
        {
          id: 31,
          kind: "ROLL",
          name: "roll",
          coating: { name: "Матовая" },
          density: 75,
        },
      ],
      edges: [{ id: "e", name: "std", bleeds: 2, spacing: 3 }],
      formats: [{ id: "A4\u241f297\u241f210", name: "A4", height: 297, width: 210 }],
      chroma: [
        {
          id: "4+4\u241f200\u241f200\u241f200\u241f200",
          name: "4+4",
          cyan: 200,
          magenta: 200,
          yellow: 200,
          black: 200,
        },
      ],
    };
    const next = applyCatalogDefaultsToForm(form, catalogsWithPacketFirst);
    expect(next.blocks[0].filmKind).toBe("ROLL");
    expect(next.blocks[0].filmCoating).toBe("Матовая");
    expect(next.blocks[0].filmDensity).toBe("75");
    expect(next.blocks[0].filmId).toBe("31");
    expect(next.blocks[0].laminate.laminatorId).toBe("20");
  });
});

describe("applyCatalogDefaultsToForm binding", () => {
  const emptyCatalogs = {
    printers: [],
    pressOperators: [],
    laminators: [],
    laminatorOperators: [],
    cutters: [],
    cutterOperators: [],
    dieCutOperators: [],
    sheets: [],
    films: [],
    edges: [],
    chroma: [],
    formats: [],
    staples: [],
    glues: [],
    springs: [],
    stapleBinders: [],
    glueBinders: [],
    spiralBinders: [],
    stapleOperators: [],
    glueOperators: [],
    spiralOperators: [],
  };

  it("should fill empty spiral ids for SPIRAL from catalogs", () => {
    const form = {
      ...emptyCalculatorForm(),
      binding: {
        ...emptyBinding(),
        type: "SPIRAL",
        side: "SHORT",
      },
    };
    const next = applyCatalogDefaultsToForm(form, {
      ...emptyCatalogs,
      springs: [{ id: 5, name: "S" }],
      spiralOperators: [{ id: 6, name: "O" }],
      spiralBinders: [{ id: 7, name: "B" }],
    });
    expect(next.binding.springId).toBe("5");
    expect(next.binding.spiralOperatorId).toBe("6");
    expect(next.binding.spiralBinderId).toBe("7");
  });

  it("should not overwrite a set springId for SPIRAL", () => {
    const form = {
      ...emptyCalculatorForm(),
      binding: {
        ...emptyBinding(),
        type: "SPIRAL",
        side: "SHORT",
        springId: "99",
        spiralOperatorId: "88",
      },
    };
    const next = applyCatalogDefaultsToForm(form, {
      ...emptyCatalogs,
      springs: [{ id: 5, name: "S" }],
      spiralOperators: [{ id: 6, name: "O" }],
      spiralBinders: [{ id: 7, name: "B" }],
    });
    expect(next.binding.springId).toBe("99");
    expect(next.binding.spiralOperatorId).toBe("88");
    expect(next.binding.spiralBinderId).toBe("7");
  });
});