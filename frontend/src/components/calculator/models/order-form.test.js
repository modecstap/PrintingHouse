import { emptyBinding } from "./form";
import { sampleForm, sampleWriteJson } from "./order-test-fixtures";
import { toCalculatorForm } from "./order-form";
import { toOrderWrite } from "./order-write";

describe("toCalculatorForm", () => {
  it("should map OrderDto to string form fields and new client keys", () => {
    const order = { id: 99, created_at: "2026-06-15T12:00:00Z", ...sampleWriteJson };
    const form = toCalculatorForm(order);
    expect(form.count).toBe("10");
    expect(form.description).toBe("Визитки");
    expect(form.partsMarkup).toBe("30");
    expect(form.bindingMarkup).toBe("0");
    expect(form.blocks[0].count).toBe("2");
    expect(form.blocks[0].paperType).toBe("Мелованная");
    expect(form.blocks[0].paperDensity).toBe("150");
    expect(form.blocks[0].pressSheet.id).toBe("1");
    expect(form.blocks[0].chromaName).toBe("4+0");
    expect(form.blocks[0].chromaManual).toBe(false);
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

  it("should map SPIRAL spring_count into form springCount", () => {
    const order = {
      id: 1,
      count: 10,
      description: "",
      product: {
        parts_markup: 0,
        binding: {
          type: "SPIRAL",
          side: "SHORT",
          spring_id: 7,
          spiral_operator_id: 8,
          spiral_binder_id: 9,
          spring_count: 1,
        },
        blocks: sampleWriteJson.product.blocks,
        operations: [],
      },
    };
    expect(toCalculatorForm(order).binding).toEqual({
      ...emptyBinding(),
      type: "SPIRAL",
      side: "SHORT",
      springId: "7",
      spiralOperatorId: "8",
      spiralBinderId: "9",
      springCount: "1",
    });
  });
});