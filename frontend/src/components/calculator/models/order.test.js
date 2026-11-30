import {
  emptyBinding,
  emptyCalculatorForm,
  calculatorFormMissingFieldLabels,
  isCalculatorFormReadyForQuote,
  toOrderReport,
  formatOrderCreatedDate,
  toOrderSummary,
} from "./order";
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