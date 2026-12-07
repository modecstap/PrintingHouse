import {
  FALLBACK_BASE_MARKUPS,
  baseMarkupsToFormStrings,
  toBaseMarkups,
} from "./base-markups";

const validTriple = {
  parts_markup: 10,
  binding_markup: 20,
  additional_work_markup: 30,
};

describe("toBaseMarkups", () => {
  it("should parse a valid triple of integers", () => {
    expect(toBaseMarkups(validTriple)).toEqual(validTriple);
  });

  it("should accept zero and negative integers", () => {
    expect(
      toBaseMarkups({
        parts_markup: 0,
        binding_markup: -5,
        additional_work_markup: 0,
      }),
    ).toEqual({
      parts_markup: 0,
      binding_markup: -5,
      additional_work_markup: 0,
    });
  });

  it.each([
    ["parts_markup", { binding_markup: 1, additional_work_markup: 1 }],
    ["binding_markup", { parts_markup: 1, additional_work_markup: 1 }],
    ["additional_work_markup", { parts_markup: 1, binding_markup: 1 }],
  ])("should reject when %s is missing", (field, partial) => {
    expect(() => toBaseMarkups(partial)).toThrow(
      `base markups: ${field} must be an integer`,
    );
  });

  it.each(["parts_markup", "binding_markup", "additional_work_markup"])(
    "should reject when %s is a float",
    (field) => {
      expect(() =>
        toBaseMarkups({ ...validTriple, [field]: 1.5 }),
      ).toThrow(`base markups: ${field} must be an integer`);
    },
  );

  it.each(["parts_markup", "binding_markup", "additional_work_markup"])(
    "should reject when %s is a string",
    (field) => {
      expect(() =>
        toBaseMarkups({ ...validTriple, [field]: "80" }),
      ).toThrow(`base markups: ${field} must be an integer`);
    },
  );
});

describe("FALLBACK_BASE_MARKUPS", () => {
  it("should use 80 for all three fields", () => {
    expect(FALLBACK_BASE_MARKUPS).toEqual({
      parts_markup: 80,
      binding_markup: 80,
      additional_work_markup: 80,
    });
  });
});

describe("baseMarkupsToFormStrings", () => {
  it("should map dto fields to form string keys", () => {
    expect(baseMarkupsToFormStrings(validTriple)).toEqual({
      partsMarkup: "10",
      bindingMarkup: "20",
      additionalWorkMarkup: "30",
    });
  });
});