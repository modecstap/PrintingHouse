import { render, screen, waitFor } from "@testing-library/react";
import App from "./App";
import { jsonResponse } from "./test-utils/json-response";
import { loadCatalogs } from "./lib/catalog-api";

jest.mock("./lib/catalog-api", () => ({
  ...jest.requireActual("./lib/catalog-api"),
  loadCatalogs: jest.fn(),
}));

function mockAuthMe(role) {
  global.fetch = jest.fn((url) => {
    if (url === "/auth/me") {
      return jsonResponse({ role });
    }
    return jsonResponse({}, 404);
  });
}

function tabLabels() {
  return screen
    .getAllByRole("tab")
    .map((node) => node.textContent?.replace("☰", "").trim());
}

describe("App tab visibility", () => {
  const originalFetch = global.fetch;

  beforeEach(() => {
    localStorage.clear();
    loadCatalogs.mockReset();
    loadCatalogs.mockResolvedValue({
      catalogs: {},
      error: null,
      errors: {},
    });
  });

  afterEach(() => {
    global.fetch = originalFetch;
    localStorage.clear();
  });

  it("should show every tab label when not authenticated", () => {
    mockAuthMe("engineer");
    render(<App />);

    expect(tabLabels()).toEqual([
      "Калькулятор",
      "Заказы",
      "Оборудование",
      "Персонал",
      "Материалы",
      "Значения",
      "Вход",
    ]);
    expect(loadCatalogs).not.toHaveBeenCalled();
  });

  it("should show all tabs for engineer", async () => {
    localStorage.setItem("access_token", "jwt");
    mockAuthMe("engineer");

    render(<App />);

    await waitFor(() => {
      expect(tabLabels()).toEqual([
        "Калькулятор",
        "Заказы",
        "Оборудование",
        "Персонал",
        "Материалы",
        "Значения",
        "Вход",
      ]);
    });
    expect(loadCatalogs).toHaveBeenCalled();
  });

  it("should hide reference tabs for sales-manager", async () => {
    localStorage.setItem("access_token", "jwt");
    mockAuthMe("sales-manager");

    render(<App />);

    await waitFor(() => {
      expect(tabLabels()).toEqual(["Калькулятор", "Заказы", "Вход"]);
    });
  });

  it("should show only auth for unassigned and skip catalog load", async () => {
    localStorage.setItem("access_token", "jwt");
    mockAuthMe("unassigned");

    render(<App />);

    await waitFor(() => {
      expect(tabLabels()).toEqual(["Вход"]);
    });
    expect(loadCatalogs).not.toHaveBeenCalled();
  });
});