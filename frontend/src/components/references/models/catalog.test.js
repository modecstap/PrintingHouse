import { coerceJsonInt } from "../../../lib/coerce-json-int";
import { toJsonDecimal } from "./catalog";
import { toPrinter, toPrinterList, toSheet, toFilm } from "../../../lib/catalog-parsers";

describe("toPrinter", () => {
  it("should return id and money fields", () => {
    expect(
      toPrinter({
        id: 1,
        name: "Принтер 1",
        startup: "10",
        cyan: "1",
        magenta: "2",
        yellow: "3",
        black: "4",
      }),
    ).toEqual({
      id: 1,
      name: "Принтер 1",
      startup: "10",
      cyan: "1",
      magenta: "2",
      yellow: "3",
      black: "4",
    });
  });
});

describe("toSheet", () => {
  it("should return paper and format", () => {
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
});

describe("toFilm", () => {
  it("should return id, name, price, density, and coating", () => {
    expect(
      toFilm({
        id: 3,
        name: "Глянец",
        kind: "ROLL",
        price: "50",
        density: 75,
        coating: { name: "Матовая" },
      }),
    ).toEqual({
      id: 3,
      name: "Глянец",
      kind: "ROLL",
      price: "50",
      density: 75,
      coating: { name: "Матовая" },
      format: null,
    });
  });
});

describe("toPrinterList", () => {
  it("should throw when payload is not an array", () => {
    expect(() => toPrinterList({})).toThrow("printer: list must be an array");
  });
});

describe("toJsonDecimal", () => {
  it("should coerce a decimal string with one or two fractional digits", () => {
    expect(toJsonDecimal("0.15")).toBe(0.15);
    expect(toJsonDecimal("0,15")).toBe(0.15);
    expect(toJsonDecimal(" 1.5 ")).toBe(1.5);
    expect(toJsonDecimal("2")).toBe(2);
  });

  it("should return trimmed string when pattern does not match", () => {
    expect(toJsonDecimal("0.151")).toBe("0.151");
    expect(toJsonDecimal("0,151")).toBe("0,151");
  });
});

describe("coerceJsonInt", () => {
  it("should coerce a decimal integer string to a number", () => {
    expect(coerceJsonInt(" 42 ")).toBe(42);
  });

  it("should return trimmed string when not an integer pattern", () => {
    expect(coerceJsonInt("12.5")).toBe("12.5");
    expect(coerceJsonInt("12,5")).toBe("12,5");
  });
});
