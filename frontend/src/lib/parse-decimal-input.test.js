import {
  DECIMAL_INPUT_STRING,
  isValidDecimalInput,
  isValidDecimalInputMax2Frac,
  normalizeDecimalInputForApi,
} from "./parse-decimal-input";

describe("isValidDecimalInput", () => {
  it("should accept dot and comma decimals", () => {
    expect(isValidDecimalInput("0.1")).toBe(true);
    expect(isValidDecimalInput("0,1")).toBe(true);
    expect(isValidDecimalInput("-2,50")).toBe(true);
  });

  it("should reject grouping and mixed separators", () => {
    expect(isValidDecimalInput("1 000,5")).toBe(false);
    expect(isValidDecimalInput("1,000.5")).toBe(false);
    expect(isValidDecimalInput("abc")).toBe(false);
    expect(isValidDecimalInput("0,1,2")).toBe(false);
  });
});

describe("isValidDecimalInputMax2Frac", () => {
  it("should reject more than two fraction digits", () => {
    expect(isValidDecimalInputMax2Frac("0,151")).toBe(false);
    expect(isValidDecimalInputMax2Frac("0.151")).toBe(false);
    expect(isValidDecimalInputMax2Frac("0,15")).toBe(true);
  });
});

describe("normalizeDecimalInputForApi", () => {
  it("should map comma to dot for valid amounts", () => {
    expect(normalizeDecimalInputForApi(" 0,1 ")).toBe("0.1");
    expect(normalizeDecimalInputForApi("0.1")).toBe("0.1");
  });

  it("should leave invalid strings unchanged", () => {
    expect(normalizeDecimalInputForApi("1,000.5")).toBe("1,000.5");
  });
});

describe("DECIMAL_INPUT_STRING", () => {
  it("should not match two separators in one value", () => {
    expect(DECIMAL_INPUT_STRING.test("1.2,3")).toBe(false);
  });
});