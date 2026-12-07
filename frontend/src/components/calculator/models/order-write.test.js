import { emptyBinding, emptyCalculatorForm } from "./form";
import { sampleForm, sampleWriteJson } from "./order-test-fixtures";
import { toOrderWrite } from "./order-write";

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
        parts_markup: 80,
        binding_markup: 0,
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
        springCount: "3",
      },
    };
    expect(toOrderWrite(form).product.binding).toEqual({
      type: "SPIRAL",
      side: "LONG",
      spring_id: 42,
      spiral_operator_id: 5,
      spiral_binder_id: 6,
      spring_count: 3,
    });
    expect(toOrderWrite(form).product.binding).not.toHaveProperty("material_price");
    expect(toOrderWrite(form).product.binding).not.toHaveProperty("salary");
  });

  it("should send binding_markup zero when binding type is empty", () => {
    expect(toOrderWrite(emptyCalculatorForm()).product.binding_markup).toBe(0);
  });

  it("should write binding_markup from the form when staple binding is set", () => {
    const form = {
      ...sampleForm(),
      bindingMarkup: "25",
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
    expect(toOrderWrite(form).product.binding_markup).toBe(25);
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