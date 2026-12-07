import {
  applyBindingTypeChange,
  emptyBinding,
  emptyBlock,
  emptyCalculatorForm,
} from "./form";

describe("emptyCalculatorForm", () => {
  it("should return the default starting values from conventions", () => {
    const form = emptyCalculatorForm();
    expect(form.binding).toEqual(emptyBinding());
    expect(form.count).toBe("0");
    expect(form.description).toBe("");
    expect(form.partsMarkup).toBe("80");
    expect(form.bindingMarkup).toBe("80");
    expect(form.additionalWorks).toEqual([]);
    expect(form.blocks).toHaveLength(1);
    const block = form.blocks[0];
    expect(block.count).toBe("0");
    expect(block.target).toEqual({ name: "", width: "0", height: "0" });
    expect(block.targetManual).toBe(false);
    expect(block).not.toHaveProperty("targetFormatId");
    expect(block.paperType).toBe("");
    expect(block.paperDensity).toBe("");
    expect(block.pressSheet).toEqual({
      id: "",
      paper: {
        name: "",
        density: "",
        thickness: "",
        price_per_kilo: "0",
      },
      format: { name: "", width: "0", height: "0" },
    });
    expect(block.lamination).toBe("DONT");
    expect(block.dieCut).toBe(false);
    expect(block.bleeds).toBe("0");
    expect(block.spacing).toBe("0");
    expect(block.edgesManual).toBe(false);
    expect(block).not.toHaveProperty("edgesCatalogId");
    expect(block).not.toHaveProperty("chromaCatalogId");
    expect(block.print).toEqual({ printerId: "", operatorId: "" });
    expect(block.laminate).toEqual({ laminatorId: "", operatorId: "" });
    expect(block.cut).toEqual({ cutterId: "", operatorId: "" });
    expect(block.dieCutOperation).toEqual({ operatorId: "" });
    expect(block.operations).toBeUndefined();
    expect(typeof block.clientKey).toBe("string");
    expect(block.clientKey.length).toBeGreaterThan(0);
  });

  it("should use custom markups when provided", () => {
    const form = emptyCalculatorForm({
      partsMarkup: "10",
      bindingMarkup: "20",
    });
    expect(form.partsMarkup).toBe("10");
    expect(form.bindingMarkup).toBe("20");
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
      springCount: "",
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
      springCount: "2",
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
      springCount: "",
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
      springCount: "",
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