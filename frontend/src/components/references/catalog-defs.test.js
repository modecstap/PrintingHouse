import { MATERIAL_CATALOGS } from "./catalog-defs";

const filmsCatalog = MATERIAL_CATALOGS.find((catalog) => catalog.key === "films");

describe("FILMS toPayload", () => {
  it("should omit format for roll film", () => {
    expect(
      filmsCatalog.toPayload({
        name: " Глянец ",
        kind: "ROLL",
        coating: "Матовая",
        price: "50",
        density: "75",
        format_name: "ignored",
        format_width: "100",
        format_height: "200",
      }),
    ).toEqual({
      name: "Глянец",
      kind: "ROLL",
      coating: { name: "Матовая" },
      price: "50",
      density: 75,
    });
  });

  it("should include format for packet film", () => {
    expect(
      filmsCatalog.toPayload({
        name: "Пакет",
        kind: "PACKET",
        coating: "Матовая",
        price: "12.5",
        density: "80",
        format_name: " A3 ",
        format_width: "320",
        format_height: "450",
      }),
    ).toEqual({
      name: "Пакет",
      kind: "PACKET",
      coating: { name: "Матовая" },
      price: "12.5",
      density: 80,
      format: {
        name: "A3",
        width: 320,
        height: 450,
      },
    });
  });
});