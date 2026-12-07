import { catalogDropdownOptions } from "./catalog-options";

describe("catalogDropdownOptions", () => {
  const items = [
    { id: 1, name: "Коротко" },
    { id: 2, name: "Другой" },
  ];
  const shortLabel = (item) => `short:${item.name}`;
  const detailLabel = (item) => `detail:${item.name}`;

  it("should use short label when option is not selected", () => {
    const options = catalogDropdownOptions(items, "", shortLabel, detailLabel);
    expect(options[0].label).toBe("short:Коротко");
    expect(options[1].label).toBe("short:Другой");
  });

  it("should use detail label when option matches selected value", () => {
    const options = catalogDropdownOptions(items, "2", shortLabel, detailLabel);
    expect(options[0].label).toBe("short:Коротко");
    expect(options[1].label).toBe("detail:Другой");
  });

  it("should return empty array when items is null or missing", () => {
    expect(catalogDropdownOptions(null, "", shortLabel, detailLabel)).toEqual(
      [],
    );
    expect(catalogDropdownOptions(undefined, "", shortLabel, detailLabel)).toEqual(
      [],
    );
  });

  it("should use short label for selected option when detail label is omitted", () => {
    const options = catalogDropdownOptions(items, "2", shortLabel);
    expect(options[0].label).toBe("short:Коротко");
    expect(options[1].label).toBe("short:Другой");
  });

  it("should set sortKey to short label for dropdown ordering", () => {
    const options = catalogDropdownOptions(items, "", shortLabel, detailLabel);
    expect(options[0].sortKey).toBe("short:Коротко");
    expect(options[1].sortKey).toBe("short:Другой");
  });
});