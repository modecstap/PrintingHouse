import {
  applyBindingTypeChange,
  applyCatalogDefaultsToForm,
  emptyBinding,
  emptyBlock,
  emptyCalculatorForm,
  calculatorFormMissingFieldLabels,
  isCalculatorFormReadyForQuote,
  toOrderWrite,
  toCalculatorForm,
  toOrderReport,
  formatOrderCreatedDate,
  toOrderSummary,
} from "./order";

const sampleWriteJson = {
  count: 10,
  description: "Визитки",
  product: {
    parts_markup: 30,
    blocks: [
      {
        specification: {
          target: { name: "Визитка", width: 90, height: 50 },
          paper_type: "Мелованная",
          paper_density: 150,
          chroma: {
            name: "4+0",
            cyan: 100,
            magenta: 100,
            yellow: 100,
            black: 100,
          },
          lamination: "ONE_ZERO",
          film_id: 2,
          die_cut: true,
          edges: { name: "", bleeds: 2, spacing: 0 },
        },
        count: 2,
        press_sheet: {
          id: 1,
          paper: {
            name: "Мелованная",
            density: 150,
            thickness: "1",
            price_per_kilo: "80.50",
          },
          format: { name: "SRA3", width: 320, height: 450 },
        },
        print: { printer_id: 1, operator_id: 4 },
        laminate: { laminator_id: 2, operator_id: 5 },
        die_cut: { operator_id: 7 },
        cut: { cutter_id: 3, operator_id: 6 },
      },
    ],
    operations: [
      { name: "Сборка", price: "10.00", description: "Вручную", markup: 15 },
    ],
  },
};

function sampleForm() {
  return {
    count: "10",
    description: "Визитки",
    partsMarkup: "30",
    binding: emptyBinding(),
    blocks: [
      {
        clientKey: "block-key",
        count: "2",
        target: { name: "Визитка", width: "90", height: "50" },
        targetFormatId: "Визитка\u241f50\u241f90",
        targetManual: false,
        paperType: "Мелованная",
        paperDensity: "150",
        paperSheetId: "1",
        paper: {
          name: "Мелованная",
          density: "150",
          thickness: "1",
          price_per_kilo: "80.50",
        },
        sheetFormat: { name: "SRA3", width: "320", height: "450" },
        chromaCatalogId: "4+0\u241f100\u241f100\u241f100\u241f100",
        chromaName: "4+0",
        chromaManual: false,
        cyan: "100",
        magenta: "100",
        yellow: "100",
        black: "100",
        lamination: "ONE_ZERO",
        filmId: "2",
        film: { name: "Глянец", price: "3.00", density: "25" },
        dieCut: true,
        bleeds: "2",
        spacing: "0",
        edgesCatalogId: "",
        edgesName: "",
        edgesManual: true,
        print: { printerId: "1", operatorId: "4" },
        laminate: { laminatorId: "2", operatorId: "5" },
        cut: { cutterId: "3", operatorId: "6" },
        dieCutOperation: { operatorId: "7" },
      },
    ],
    additionalWorks: [
      {
        clientKey: "work-key",
        name: "Сборка",
        price: "10.00",
        description: "Вручную",
        markup: "15",
      },
    ],
  };
}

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
    expect(next.blocks[0].paperSheetId).toBe("");
    expect(next.blocks[0].paperType).toBe("");
    expect(next.blocks[0].paperDensity).toBe("");
    expect(next.blocks[0].targetManual).toBe(false);
    expect(next.blocks[0].target.name).toBe("A4");
    expect(next.blocks[0].target.width).toBe("210");
    expect(next.blocks[0].target.height).toBe("297");
    expect(next.blocks[0].edgesManual).toBe(false);
    expect(next.blocks[0].edgesCatalogId).toBe("std\u241f2\u241f3");
    expect(next.blocks[0].bleeds).toBe("2");
    expect(next.blocks[0].spacing).toBe("3");
    expect(next.blocks[0].chromaCatalogId).toBe(
      "4+4\u241f200\u241f200\u241f200\u241f200",
    );
    expect(next.blocks[0].chromaManual).toBe(false);
    expect(next.blocks[0].print.printerId).toBe("7");
    expect(next.blocks[0].print.operatorId).toBe("3");
    expect(next.blocks[0].cut.cutterId).toBe("8");
    expect(next.blocks[0].cut.operatorId).toBe("9");
  });
});

describe("emptyCalculatorForm", () => {
  it("should return the default starting values from conventions", () => {
    const form = emptyCalculatorForm();
    expect(form.binding).toEqual(emptyBinding());
    expect(form.count).toBe("0");
    expect(form.description).toBe("");
    expect(form.partsMarkup).toBe("0");
    expect(form.additionalWorks).toEqual([]);
    expect(form.blocks).toHaveLength(1);
    const block = form.blocks[0];
    expect(block.count).toBe("0");
    expect(block.target).toEqual({ name: "", width: "0", height: "0" });
    expect(block.targetFormatId).toBe("");
    expect(block.targetManual).toBe(false);
    expect(block.paperType).toBe("");
    expect(block.paperDensity).toBe("");
    expect(block.paperSheetId).toBe("");
    expect(block.paper).toEqual({
      name: "",
      density: "",
      thickness: "",
      price_per_kilo: "0",
    });
    expect(block.sheetFormat).toEqual({ name: "", width: "0", height: "0" });
    expect(block.lamination).toBe("DONT");
    expect(block.dieCut).toBe(false);
    expect(block.bleeds).toBe("0");
    expect(block.spacing).toBe("0");
    expect(block.edgesCatalogId).toBe("");
    expect(block.edgesManual).toBe(false);
    expect(block.print).toEqual({ printerId: "", operatorId: "" });
    expect(block.laminate).toEqual({ laminatorId: "", operatorId: "" });
    expect(block.cut).toEqual({ cutterId: "", operatorId: "" });
    expect(block.dieCutOperation).toEqual({ operatorId: "" });
    expect(block.operations).toBeUndefined();
    expect(typeof block.clientKey).toBe("string");
    expect(block.clientKey.length).toBeGreaterThan(0);
  });
});

describe("calculatorFormMissingFieldLabels", () => {
  it("should list order and block fields for the empty default form", () => {
    const missing = calculatorFormMissingFieldLabels(emptyCalculatorForm());
    expect(missing.some((label) => label.startsWith("Переплёт:"))).toBe(false);
    expect(missing).toContain("Тираж");
    expect(missing).toContain("Листов");
    expect(missing).toContain("Ширина");
    expect(missing).toContain("Высота");
    expect(missing).toContain("Тип");
    expect(missing).toContain("Плотность");
    expect(missing).toContain("Печатный лист");
    expect(missing).toContain("Цветность");
    expect(missing.some((label) => label.startsWith("Печать:") && label.includes("Цветность"))).toBe(
      false,
    );
    expect(missing).not.toContain("Печать: Цветность");
    expect(missing.some((label) => label.includes("Резак"))).toBe(false);
  });

  it("should be empty for a fully filled sample form", () => {
    expect(calculatorFormMissingFieldLabels(sampleForm())).toEqual([]);
  });

  it("should list staple binding fields when type is STAPLE and fields are empty", () => {
    const form = {
      ...emptyCalculatorForm(),
      binding: {
        ...emptyBinding(),
        type: "STAPLE",
      },
    };
    const missing = calculatorFormMissingFieldLabels(form);
    expect(missing).toContain("Переплёт: Сторона");
    expect(missing).toContain("Переплёт: Скоба");
    expect(missing).toContain("Переплёт: Станок");
    expect(missing).toContain("Переплёт: Оператор");
    expect(missing).toContain("Переплёт: Количество скоб");
    expect(missing).not.toContain("Переплёт: Зарплата");
    expect(missing).not.toContain("Переплёт: Цена материала");
    expect(isCalculatorFormReadyForQuote(form)).toBe(false);
  });

  it("should require spiral catalog ids without material price or salary", () => {
    const form = {
      ...emptyCalculatorForm(),
      binding: {
        ...emptyBinding(),
        type: "SPIRAL",
        side: "SHORT",
      },
    };
    const missing = calculatorFormMissingFieldLabels(form);
    expect(missing).toContain("Переплёт: Пружина");
    expect(missing).toContain("Переплёт: Станок");
    expect(missing).toContain("Переплёт: Оператор");
    expect(missing).not.toContain("Переплёт: Цена материала");
    expect(missing).not.toContain("Переплёт: Зарплата");
  });

  it("should accept zero hardcover salary as coercible money", () => {
    const form = {
      ...sampleForm(),
      binding: {
        ...emptyBinding(),
        type: "HARDCOVER",
        side: "SHORT",
        salary: "0",
      },
    };
    expect(calculatorFormMissingFieldLabels(form)).not.toContain("Переплёт: Зарплата");
  });

  it("should produce no binding missing labels for a filled staple binding", () => {
    const form = {
      ...sampleForm(),
      binding: {
        ...emptyBinding(),
        type: "STAPLE",
        side: "SHORT",
        stapleId: "1",
        stapleOperatorId: "2",
        stapleBinderId: "3",
        stapleCount: "2",
      },
    };
    const missing = calculatorFormMissingFieldLabels(form).filter((label) =>
      label.startsWith("Переплёт:"),
    );
    expect(missing).toEqual([]);
  });

  it("should require the missing cut field when only one id is filled", () => {
    const form = {
      ...sampleForm(),
      blocks: [
        {
          ...sampleForm().blocks[0],
          cut: { cutterId: "3", operatorId: "" },
        },
      ],
    };
    expect(calculatorFormMissingFieldLabels(form)).toContain("Рез: Оператор");
  });
});

describe("isCalculatorFormReadyForQuote", () => {
  it("should be false for the empty default form", () => {
    expect(isCalculatorFormReadyForQuote(emptyCalculatorForm())).toBe(false);
  });

  it("should be true for a fully filled sample form", () => {
    expect(isCalculatorFormReadyForQuote(sampleForm())).toBe(true);
  });

  it("should be false when an additional work name is empty", () => {
    const form = {
      ...sampleForm(),
      additionalWorks: [
        {
          clientKey: "work-key",
          name: "",
          price: "10.00",
          description: "x",
          markup: "0",
        },
      ],
    };
    expect(isCalculatorFormReadyForQuote(form)).toBe(false);
  });

  it("should be false when only one cut id is filled", () => {
    const form = {
      ...sampleForm(),
      blocks: [
        {
          ...sampleForm().blocks[0],
          cut: { cutterId: "", operatorId: "6" },
        },
      ],
    };
    expect(isCalculatorFormReadyForQuote(form)).toBe(false);
  });
});

describe("toOrderWrite", () => {
  it("should map the sample form to OrderWriteDto without client keys", () => {
    expect(toOrderWrite(sampleForm())).toEqual(sampleWriteJson);
  });

  it("should map zeros and empty additional works", () => {
    const form = emptyCalculatorForm();
    expect(toOrderWrite(form)).toEqual({
      count: 0,
      description: "",
      product: {
        parts_markup: 0,
        blocks: [
          {
            specification: {
              target: { name: "", width: 0, height: 0 },
              paper_type: "",
              paper_density: "",
              chroma: {
                name: "",
                cyan: "",
                magenta: "",
                yellow: "",
                black: "",
              },
              lamination: "DONT",
              film_id: null,
              die_cut: false,
              edges: { name: "", bleeds: 0, spacing: 0 },
            },
            count: 0,
            press_sheet: {
              id: "",
              paper: {
                name: "",
                density: "",
                thickness: "",
                price_per_kilo: "0",
              },
              format: { name: "", width: 0, height: 0 },
            },
            print: { printer_id: "", operator_id: "" },
            laminate: null,
            die_cut: null,
            cut: null,
          },
        ],
        operations: [],
      },
    });
  });

  it("should send an empty printer id as an empty string", () => {
    const form = emptyCalculatorForm();
    form.blocks[0].print.printerId = "";
    const body = toOrderWrite(form);
    expect(body.product.blocks[0].print.printer_id).toBe("");
  });

  it("should omit product.binding when binding type is empty", () => {
    const body = toOrderWrite(emptyCalculatorForm());
    expect(body.product).not.toHaveProperty("binding");
  });

  it("should write STAPLE binding with four staple keys and no salary", () => {
    const form = {
      ...sampleForm(),
      binding: {
        ...emptyBinding(),
        type: "STAPLE",
        side: "SHORT",
        stapleId: "1",
        stapleOperatorId: "2",
        stapleBinderId: "3",
        stapleCount: "4",
      },
    };
    expect(toOrderWrite(form).product.binding).toEqual({
      type: "STAPLE",
      side: "SHORT",
      staple_id: 1,
      staple_operator_id: 2,
      staple_binder_id: 3,
      staple_count: 4,
    });
    expect(toOrderWrite(form).product.binding).not.toHaveProperty("salary");
    expect(toOrderWrite(form).product.binding).not.toHaveProperty("material_price");
  });

  it("should write SPIRAL binding without material_price", () => {
    const form = {
      ...sampleForm(),
      binding: {
        ...emptyBinding(),
        type: "SPIRAL",
        side: "LONG",
        springId: "42",
        spiralOperatorId: "5",
        spiralBinderId: "6",
      },
    };
    expect(toOrderWrite(form).product.binding).toEqual({
      type: "SPIRAL",
      side: "LONG",
      spring_id: 42,
      spiral_operator_id: 5,
      spiral_binder_id: 6,
    });
    expect(toOrderWrite(form).product.binding).not.toHaveProperty("material_price");
    expect(toOrderWrite(form).product.binding).not.toHaveProperty("salary");
  });

  it("should write HARDCOVER binding with side and salary only", () => {
    const form = {
      ...sampleForm(),
      binding: {
        ...emptyBinding(),
        type: "HARDCOVER",
        side: "SHORT",
        salary: "12.50",
      },
    };
    expect(toOrderWrite(form).product.binding).toEqual({
      type: "HARDCOVER",
      side: "SHORT",
      salary: "12.50",
    });
  });
});

describe("toCalculatorForm", () => {
  it("should map OrderDto to string form fields and new client keys", () => {
    const order = { id: 99, created_at: "2026-06-15T12:00:00Z", ...sampleWriteJson };
    const form = toCalculatorForm(order);
    expect(form.count).toBe("10");
    expect(form.description).toBe("Визитки");
    expect(form.partsMarkup).toBe("30");
    expect(form.blocks[0].count).toBe("2");
    expect(form.blocks[0].paperType).toBe("Мелованная");
    expect(form.blocks[0].paperDensity).toBe("150");
    expect(form.blocks[0].paperSheetId).toBe("1");
    expect(form.blocks[0].chromaCatalogId).toBe(
      "4+0\u241f100\u241f100\u241f100\u241f100",
    );
    expect(form.blocks[0].chromaName).toBe("4+0");
    expect(form.blocks[0].cyan).toBe("100");
    expect(form.blocks[0].lamination).toBe("ONE_ZERO");
    expect(form.blocks[0].filmId).toBe("2");
    expect(form.blocks[0].dieCut).toBe(true);
    expect(form.blocks[0].print.printerId).toBe("1");
    expect(form.blocks[0].dieCutOperation.operatorId).toBe("7");
    expect(form.additionalWorks[0].price).toBe("10.00");
    expect(form.blocks[0].clientKey).toMatch(/\S/);
    expect(form.additionalWorks[0].clientKey).toMatch(/\S/);
    expect(toOrderWrite(form)).toEqual(sampleWriteJson);
  });

  it("should throw when product has zero blocks", () => {
    expect(() =>
      toCalculatorForm({
        id: 1,
        count: 1,
        product: { parts_markup: 0, blocks: [], operations: [] },
      }),
    ).toThrow("order: product.blocks must not be empty");
  });

  it("should map product.binding into form.binding", () => {
    const order = {
      id: 1,
      count: 10,
      description: "",
      product: {
        parts_markup: 0,
        binding: {
          type: "GLUE",
          side: "LONG",
          glue_id: 1,
          glue_operator_id: 2,
          glue_binder_id: 3,
        },
        blocks: sampleWriteJson.product.blocks,
        operations: [],
      },
    };
    expect(toCalculatorForm(order).binding).toEqual({
      ...emptyBinding(),
      type: "GLUE",
      side: "LONG",
      glueId: "1",
      glueOperatorId: "2",
      glueBinderId: "3",
    });
  });

  it("should use emptyBinding when product has no binding", () => {
    const order = { id: 1, count: 10, description: "", ...sampleWriteJson };
    expect(toCalculatorForm(order).binding).toEqual(emptyBinding());
  });
});

describe("applyBindingTypeChange", () => {
  const sampleCatalogs = {
    staples: [{ id: 1, name: "Staple A" }],
    stapleOperators: [{ id: 2, name: "Op A" }],
    stapleBinders: [{ id: 3, name: "Binder A" }],
    glues: [{ id: 4, name: "Glue A" }],
    glueOperators: [{ id: 5, name: "Op B" }],
    glueBinders: [{ id: 6, name: "Binder B" }],
    springs: [{ id: 11, name: "Spring A" }],
    spiralOperators: [{ id: 12, name: "Op C" }],
    spiralBinders: [{ id: 13, name: "Binder C" }],
  };

  it("should reset to emptyBinding when type is cleared", () => {
    expect(
      applyBindingTypeChange(
        {
          ...emptyBinding(),
          type: "STAPLE",
          side: "SHORT",
          stapleId: "1",
        },
        "",
        sampleCatalogs,
      ),
    ).toEqual(emptyBinding());
  });

  it("should keep side and clear other type ids when switching to GLUE", () => {
    const binding = {
      ...emptyBinding(),
      type: "STAPLE",
      side: "SHORT",
      stapleId: "9",
      stapleOperatorId: "8",
      stapleBinderId: "7",
      stapleCount: "2",
      salary: "5",
    };
    expect(applyBindingTypeChange(binding, "GLUE", sampleCatalogs)).toEqual({
      type: "GLUE",
      side: "SHORT",
      stapleId: "",
      stapleOperatorId: "",
      stapleBinderId: "",
      stapleCount: "",
      glueId: "4",
      glueOperatorId: "5",
      glueBinderId: "6",
      springId: "",
      spiralOperatorId: "",
      spiralBinderId: "",
      salary: "",
    });
  });

  it("should clear staple ids and salary when switching from SPIRAL to STAPLE", () => {
    const binding = {
      ...emptyBinding(),
      type: "SPIRAL",
      side: "LONG",
      springId: "7",
      spiralOperatorId: "12",
      spiralBinderId: "13",
      salary: "3",
    };
    expect(applyBindingTypeChange(binding, "STAPLE", sampleCatalogs)).toEqual({
      type: "STAPLE",
      side: "LONG",
      stapleId: "1",
      stapleOperatorId: "2",
      stapleBinderId: "3",
      stapleCount: "",
      glueId: "",
      glueOperatorId: "",
      glueBinderId: "",
      springId: "",
      spiralOperatorId: "",
      spiralBinderId: "",
      salary: "",
    });
  });

  it("should pick the first catalog ids when switching to SPIRAL", () => {
    const binding = {
      ...emptyBinding(),
      type: "STAPLE",
      side: "SHORT",
      stapleId: "1",
      salary: "1",
    };
    expect(applyBindingTypeChange(binding, "SPIRAL", sampleCatalogs)).toEqual({
      type: "SPIRAL",
      side: "SHORT",
      stapleId: "",
      stapleOperatorId: "",
      stapleBinderId: "",
      stapleCount: "",
      glueId: "",
      glueOperatorId: "",
      glueBinderId: "",
      springId: "11",
      spiralOperatorId: "12",
      spiralBinderId: "13",
      salary: "",
    });
  });

  it("should not carry salary when switching to HARDCOVER", () => {
    const binding = {
      ...emptyBinding(),
      type: "STAPLE",
      side: "SHORT",
      stapleId: "1",
      salary: "99",
    };
    expect(applyBindingTypeChange(binding, "HARDCOVER", sampleCatalogs)).toEqual({
      ...emptyBinding(),
      type: "HARDCOVER",
      side: "SHORT",
    });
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

describe("toOrderReport", () => {
  it("should return report fields when prices and impositions are valid", () => {
    expect(
      toOrderReport({
        product_price: "12.5",
        order_price: "125",
        income: "50.00",
        impositions: [4, 2],
      }),
    ).toEqual({
      product_price: "12.5",
      order_price: "125",
      income: "50.00",
      impositions: [4, 2],
    });
  });

  it("should throw when a price field is missing", () => {
    expect(() =>
      toOrderReport({
        order_price: "1",
        income: "0",
        impositions: [],
      }),
    ).toThrow("order report: product_price");
  });
});

describe("formatOrderCreatedDate", () => {
  it("should format an ISO date for ru-RU locale", () => {
    expect(formatOrderCreatedDate("2026-06-15T12:00:00Z")).toBe("15.06.2026");
  });

  it("should throw when the string is not a valid date", () => {
    expect(() => formatOrderCreatedDate("not-a-date")).toThrow(
      "order: created_at is not a valid date",
    );
  });
});

describe("toOrderSummary", () => {
  it("should return id, count, description, and created_at", () => {
    expect(
      toOrderSummary({
        id: 3,
        count: 10,
        description: "Визитки",
        created_at: "2026-06-15T12:00:00Z",
      }),
    ).toEqual({
      id: 3,
      count: 10,
      description: "Визитки",
      created_at: "2026-06-15T12:00:00Z",
    });
  });

  it("should default description to an empty string", () => {
    expect(
      toOrderSummary({ id: 3, count: 10, created_at: "2026-06-15T12:00:00Z" }),
    ).toEqual({
      id: 3,
      count: 10,
      description: "",
      created_at: "2026-06-15T12:00:00Z",
    });
  });

  it("should throw when id is a string", () => {
    expect(() =>
      toOrderSummary({ id: "3", count: 10, created_at: "2026-06-15T12:00:00Z" }),
    ).toThrow("order: id must be a number");
  });

  it("should throw when created_at is missing", () => {
    expect(() => toOrderSummary({ id: 3, count: 10 })).toThrow(
      "order: created_at must be a non-empty string",
    );
  });
});