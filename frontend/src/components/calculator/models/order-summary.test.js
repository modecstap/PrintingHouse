import { formatOrderCreatedDate, toOrderSummary } from "./order-summary";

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