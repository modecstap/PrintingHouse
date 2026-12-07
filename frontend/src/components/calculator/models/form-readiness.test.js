import { emptyBinding, emptyCalculatorForm } from "./form";
import {
  calculatorFormMissingFieldLabels,
  isCalculatorFormReadyForQuote,
} from "./form-readiness";
import { sampleForm } from "./order-test-fixtures";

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
    expect(missing).toContain("Переплёт: Количество пружин");
    expect(missing).not.toContain("Переплёт: Цена материала");
    expect(missing).not.toContain("Переплёт: Зарплата");
  });

  it("should require binding markup when binding type is set", () => {
    const form = {
      ...emptyCalculatorForm(),
      binding: {
        ...emptyBinding(),
        type: "STAPLE",
        side: "SHORT",
        stapleId: "1",
        stapleOperatorId: "2",
        stapleBinderId: "3",
        stapleCount: "4",
      },
      bindingMarkup: "x",
    };
    const missing = calculatorFormMissingFieldLabels(form);
    expect(missing).toContain("Переплёт: Наценка");
  });

  it("should not require binding markup when binding type is empty", () => {
    expect(
      calculatorFormMissingFieldLabels(emptyCalculatorForm()),
    ).not.toContain("Переплёт: Наценка");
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

  it("should accept comma decimals in additional work price", () => {
    const form = {
      ...sampleForm(),
      additionalWorks: [
        {
          ...sampleForm().additionalWorks[0],
          price: "10,50",
        },
      ],
    };
    expect(
      calculatorFormMissingFieldLabels(form).some((label) =>
        label.includes("Стоимость"),
      ),
    ).toBe(false);
    expect(isCalculatorFormReadyForQuote(form)).toBe(true);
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

  it("should omit hidden equipment and binding-detail labels for sales-manager", () => {
    const form = {
      ...emptyCalculatorForm(),
      binding: {
        ...emptyBinding(),
        type: "STAPLE",
      },
    };
    const missing = calculatorFormMissingFieldLabels(form, "sales-manager");
    expect(missing).not.toContain("Печатный лист");
    expect(missing).not.toContain("Переплёт: Скоба");
    expect(missing).not.toContain("Переплёт: Станок");
    expect(missing).not.toContain("Переплёт: Оператор");
    expect(missing).toContain("Переплёт: Сторона");
    expect(missing).toContain("Переплёт: Количество скоб");
  });

  it("should omit hidden spiral catalog labels for sales-manager", () => {
    const form = {
      ...emptyCalculatorForm(),
      binding: {
        ...emptyBinding(),
        type: "SPIRAL",
      },
    };
    const missing = calculatorFormMissingFieldLabels(form, "sales-manager");
    expect(missing).not.toContain("Переплёт: Пружина");
    expect(missing).not.toContain("Переплёт: Станок");
    expect(missing).not.toContain("Переплёт: Оператор");
    expect(missing).toContain("Переплёт: Количество пружин");
  });

  it("should allow quote readiness for sales-manager when only visible fields are filled", () => {
    const base = sampleForm();
    const block = {
      ...base.blocks[0],
      pressSheet: { ...base.blocks[0].pressSheet, id: "" },
      print: { printerId: "", operatorId: "" },
      laminate: { laminatorId: "", operatorId: "" },
      cut: { cutterId: "", operatorId: "" },
      dieCutOperation: { operatorId: "" },
    };
    const form = {
      ...base,
      binding: {
        ...emptyBinding(),
        type: "STAPLE",
        side: "SHORT",
        stapleCount: "2",
      },
      blocks: [block],
    };
    expect(isCalculatorFormReadyForQuote(form, "engineer")).toBe(false);
    expect(isCalculatorFormReadyForQuote(form, "sales-manager")).toBe(true);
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