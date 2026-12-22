import { visibleTabs } from "./visible-tabs";

const ALL_TABS = [
  { id: "calculator", label: "Калькулятор" },
  { id: "orders", label: "Заказы" },
  { id: "references-equipment", label: "Оборудование" },
  { id: "references-staff", label: "Персонал" },
  { id: "references-materials", label: "Материалы" },
  { id: "reference-values", label: "Значения" },
  { id: "auth", label: "Вход" },
];

function tabIds(tabs) {
  return tabs.map((tab) => tab.id);
}

describe("visibleTabs", () => {
  it("should return all tabs when not authenticated", () => {
    expect(
      tabIds(visibleTabs(ALL_TABS, { isAuthenticated: false, role: undefined })),
    ).toEqual(tabIds(ALL_TABS));
  });

  it("should return all tabs for engineer", () => {
    expect(
      tabIds(
        visibleTabs(ALL_TABS, { isAuthenticated: true, role: "engineer" }),
      ),
    ).toEqual(tabIds(ALL_TABS));
  });

  it("should hide reference catalog tabs for sales-manager", () => {
    expect(
      tabIds(
        visibleTabs(ALL_TABS, {
          isAuthenticated: true,
          role: "sales-manager",
        }),
      ),
    ).toEqual(["calculator", "orders", "auth"]);
  });

  it.each([undefined, "unassigned"])(
    "should show only auth when authenticated with role %s",
    (role) => {
      expect(
        tabIds(visibleTabs(ALL_TABS, { isAuthenticated: true, role })),
      ).toEqual(["auth"]);
    },
  );
});