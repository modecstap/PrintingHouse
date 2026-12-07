import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import Calculator from "./calculator";
import { emptyBlock, emptyCalculatorForm } from "./models/form";
import { toOrderReport } from "./models/order-report";
import { jsonResponse } from "../../test-utils/json-response";
import { renderWithToken } from "../../test-utils/render-with-token";

const PRINTER = {
  id: 1,
  name: "Принтер 1",
  startup: "10",
  cyan: "0.1",
  magenta: "0.2",
  yellow: "0.3",
  black: "0.4",
};

const PRESS_OPERATOR = { id: 4, name: "№ 4", salary_by_operation: "5" };
const LAMINATOR_OPERATOR = {
  id: 5,
  name: "Оператор 5",
  salary_by_operation: "6",
};
const CUTTER = { id: 2, name: "Резак 2", max_stack: 40 };
const CUTTER_OPERATOR = {
  id: 6,
  name: "Оператор 6",
  salary_by_operation: "7",
};

const QUOTE_REPORT_RAW = {
  product_price: "12.50",
  order_price: "125.00",
  income: "30.00",
  impositions: [8],
};

const SHEET_FORMAT = { name: "SRA3", width: 320, height: 450 };

const SAMPLE_SPRINGS = [
  {
    id: 7,
    name: "Пружина 6",
    kind: "BOBBIN",
    price: "12.5",
    length: null,
    diameter: 9,
  },
];

const SPIRAL_OPERATOR = { id: 8, name: "Спир Оп", salary_by_operation: "5" };
const SPIRAL_BINDER = { id: 9, name: "Спир Станок", startup: "10" };

const FILTER_TEST_SHEETS = [
  {
    id: 1,
    paper: { name: "офсет", density: 80, thickness: 1, price_per_kilo: "50" },
    format: SHEET_FORMAT,
  },
  {
    id: 2,
    paper: { name: "офсет", density: 120, thickness: 1, price_per_kilo: "60" },
    format: SHEET_FORMAT,
  },
  {
    id: 3,
    paper: {
      name: "мелованная",
      density: 150,
      thickness: 1,
      price_per_kilo: "80",
    },
    format: SHEET_FORMAT,
  },
  {
    id: 4,
    paper: { name: "офсет", density: 80, thickness: 1, price_per_kilo: "55" },
    format: { name: "A3", width: 297, height: 420 },
  },
  {
    id: 5,
    paper: {
      name: "мелованная",
      density: 80,
      thickness: 1,
      price_per_kilo: "70",
    },
    format: SHEET_FORMAT,
  },
];

function blockSection(partNumber) {
  return screen.getByText(`Часть ${partNumber}`).closest("section");
}

const DEFAULT_BASE_MARKUPS_BODY = {
  parts_markup: 80,
  binding_markup: 80,
  additional_work_markup: 80,
};

function stubCatalogFetch(overrides = {}) {
  const { authMe, baseMarkups, ...catalogOverrides } = overrides;
  const authMeResponse = authMe ?? { role: "engineer" };
  const baseMarkupsBody = baseMarkups ?? DEFAULT_BASE_MARKUPS_BODY;
  const catalogs = {
    printers: [PRINTER],
    laminators: [],
    cutters: [CUTTER],
    pressOperators: [PRESS_OPERATOR],
    laminatorOperators: [LAMINATOR_OPERATOR],
    cutterOperators: [CUTTER_OPERATOR],
    dieCutOperators: [],
    sheets: [
      {
        id: 1,
        paper: { name: "A", density: 150, thickness: 1, price_per_kilo: "80" },
        format: { name: "SRA3", width: 320, height: 450 },
      },
    ],
    films: [],
    staples: [],
    glues: [],
    springs: [],
    stapleBinders: [],
    glueBinders: [],
    spiralBinders: [],
    stapleOperators: [],
    glueOperators: [],
    spiralOperators: [],
    edges: [],
    chroma: [
      {
        name: "4+4",
        cyan: 200,
        magenta: 200,
        yellow: 200,
        black: 200,
      },
    ],
    formats: [],
    coatings: [],
    ...catalogOverrides,
  };

  return jest.fn((url, options) => {
    if (options?.method && options.method !== "GET") {
      return jsonResponse({}, 404);
    }
    if (url === "/auth/me") {
      if (authMeResponse.status === 403) {
        return jsonResponse(
          {
            detail:
              authMeResponse.detail ?? "Неизвестная роль пользователя",
          },
          403,
        );
      }
      return jsonResponse({ role: authMeResponse.role ?? "engineer" });
    }
    if (url === "/api/equipment/printers") {
      return jsonResponse(catalogs.printers);
    }
    if (url === "/api/equipment/laminators") {
      return jsonResponse(catalogs.laminators);
    }
    if (url === "/api/equipment/cutters") {
      return jsonResponse(catalogs.cutters);
    }
    if (url === "/api/staff/press-operators") {
      return jsonResponse(catalogs.pressOperators);
    }
    if (url === "/api/staff/laminator-operators") {
      return jsonResponse(catalogs.laminatorOperators);
    }
    if (url === "/api/staff/cutter-operators") {
      return jsonResponse(catalogs.cutterOperators);
    }
    if (url === "/api/staff/die-cut-operators") {
      return jsonResponse(catalogs.dieCutOperators);
    }
    if (url === "/api/materials/sheets") {
      return jsonResponse(catalogs.sheets);
    }
    if (url === "/api/materials/films") {
      return jsonResponse(catalogs.films);
    }
    if (url === "/api/materials/staples") {
      return jsonResponse(catalogs.staples);
    }
    if (url === "/api/materials/glues") {
      return jsonResponse(catalogs.glues);
    }
    if (url === "/api/materials/springs") {
      return jsonResponse(catalogs.springs ?? []);
    }
    if (url === "/api/equipment/staple-binders") {
      return jsonResponse(catalogs.stapleBinders);
    }
    if (url === "/api/equipment/glue-binders") {
      return jsonResponse(catalogs.glueBinders);
    }
    if (url === "/api/equipment/spiral-binders") {
      return jsonResponse(catalogs.spiralBinders);
    }
    if (url === "/api/staff/staple-operators") {
      return jsonResponse(catalogs.stapleOperators);
    }
    if (url === "/api/staff/glue-operators") {
      return jsonResponse(catalogs.glueOperators);
    }
    if (url === "/api/staff/spiral-operators") {
      return jsonResponse(catalogs.spiralOperators);
    }
    if (url === "/api/edges") {
      return jsonResponse(catalogs.edges);
    }
    if (url === "/api/chroma") {
      return jsonResponse(catalogs.chroma);
    }
    if (url === "/api/formats") {
      return jsonResponse(catalogs.formats);
    }
    if (url === "/api/coatings") {
      return jsonResponse(catalogs.coatings);
    }
    if (url === "/api/references") {
      return jsonResponse([]);
    }
    if (url === "/api/base-markups") {
      return jsonResponse(baseMarkupsBody);
    }
    if (url === "/api/orders/quote" && options?.method === "POST") {
      return jsonResponse(QUOTE_REPORT_RAW);
    }
  });
}

const SEED_BASE_MARKUPS = {
  parts_markup: 10,
  binding_markup: 20,
  additional_work_markup: 30,
};

function orderPartsMarkupField() {
  return document.getElementById("order-parts-markup");
}

function bindingMarkupField() {
  return document.getElementById("calculator-binding-markup");
}

async function waitForBaseMarkupsSeeded(partsMarkup = 10) {
  await waitFor(() => {
    expect(orderPartsMarkupField()).toHaveValue(partsMarkup);
  });
}

const SAMPLE_PRODUCT = {
  parts_markup: 30,
  blocks: [
    {
      count: 2,
      specification: {
        target: { name: "Визитка", width: 90, height: 50 },
        paper_type: "A",
        paper_density: 150,
        chroma: {
          name: "4+4",
          cyan: 200,
          magenta: 200,
          yellow: 200,
          black: 200,
        },
        lamination: "DONT",
        film_id: null,
        die_cut: false,
        edges: { name: "", bleeds: 2, spacing: 5 },
      },
      press_sheet: {
        id: 1,
        paper: { name: "A", density: 150, thickness: "1", price_per_kilo: "80" },
        format: { name: "SRA3", width: 320, height: 450 },
      },
      print: { printer_id: 1, operator_id: 4 },
      laminate: null,
      die_cut: null,
      cut: null,
    },
  ],
  operations: [],
};

const ORDER_DTO = {
  id: 42,
  count: 100,
  description: "Тестовый заказ",
  created_at: "2026-06-15T12:00:00Z",
  product: SAMPLE_PRODUCT,
};

async function selectTypeAndDensity(section, type, density) {
  await userEvent.selectOptions(
    within(section).getByLabelText("Плотность:"),
    density,
  );
  await userEvent.selectOptions(within(section).getByLabelText("Тип:"), type);
}

async function selectPressSheet(section, sheetId) {
  await userEvent.selectOptions(
    within(section).getByLabelText("Лист:"),
    sheetId,
  );
}

async function fillMandatoryVisibleBlockFields() {
  const section = blockSection(1);
  await userEvent.clear(screen.getByLabelText("Листов:"));
  await userEvent.type(screen.getByLabelText("Листов:"), "1");
  await selectTypeAndDensity(section, "A", "150");
  await userEvent.selectOptions(
    screen.getByLabelText("Цветность:"),
    "4+4\u241f200\u241f200\u241f200\u241f200",
  );
}

async function fillMandatoryPrintAndCut() {
  const section = blockSection(1);
  await userEvent.clear(screen.getByLabelText("Листов:"));
  await userEvent.type(screen.getByLabelText("Листов:"), "1");
  await selectTypeAndDensity(section, "A", "150");
  await selectPressSheet(section, "1");
  const printRegion = screen.getByRole("region", { name: /Печать/i });
  await userEvent.selectOptions(
    within(printRegion).getByLabelText("Принтер:"),
    "1",
  );
  await userEvent.selectOptions(
    within(printRegion).getByLabelText("печатник:"),
    "4",
  );
  await userEvent.selectOptions(
    screen.getByLabelText("Цветность:"),
    "4+4\u241f200\u241f200\u241f200\u241f200",
  );
  const cutRegion = screen.getByRole("region", { name: /^Рез$/i });
  await userEvent.selectOptions(
    within(cutRegion).getByLabelText("Резак:"),
    "2",
  );
  await userEvent.selectOptions(
    within(cutRegion).getByLabelText("Оператор:"),
    "6",
  );
}

function quotePostBody(fetchMock) {
  const quoteCall = fetchMock.mock.calls.find(
    ([u, o]) => u === "/api/orders/quote" && o?.method === "POST",
  );
  return quoteCall ? JSON.parse(quoteCall[1].body) : undefined;
}

function missingFieldLabels() {
  const section = screen.getByText("Пропущено:").closest("section");
  return within(section).getAllByRole("listitem").map((li) => li.textContent);
}

async function waitForCalculatorReady() {
  await waitFor(() => {
    expect(screen.getByLabelText("Тираж:")).toBeInTheDocument();
  });
}

async function waitForCatalogs(fetchMock = global.fetch) {
  await waitFor(() => {
    const catalogUrls = [
      "/api/equipment/printers",
      "/api/equipment/laminators",
      "/api/equipment/cutters",
      "/api/staff/press-operators",
      "/api/staff/laminator-operators",
      "/api/staff/cutter-operators",
      "/api/staff/die-cut-operators",
      "/api/materials/sheets",
      "/api/materials/films",
      "/api/materials/springs",
      "/api/edges",
      "/api/chroma",
      "/api/coatings",
    ];
    for (const url of catalogUrls) {
      expect(fetchMock).toHaveBeenCalledWith(
        url,
        expect.objectContaining({ method: "GET" }),
      );
    }
  });
}

describe("Calculator", () => {
  const originalFetch = global.fetch;

  afterEach(() => {
    global.fetch = originalFetch;
    localStorage.clear();
  });

  it("should show the quote report when the form is complete", async () => {
  let resolveQuote;
    const quotePending = new Promise((resolve) => {
      resolveQuote = resolve;
    });

    global.fetch = jest.fn((url, options) => {
      if (url === "/api/orders/quote" && options?.method === "POST") {
        return quotePending.then(() => jsonResponse(QUOTE_REPORT_RAW));
      }
      return stubCatalogFetch()(url, options);
    });

    renderWithToken(<Calculator />);
    await waitForCatalogs();
    expect(
      screen.getByRole("heading", { name: "Калькулятор", level: 1 }),
    ).toBeInTheDocument();
    await waitForCalculatorReady();

    expect(screen.getByText("Пропущено:")).toBeInTheDocument();
    expect(screen.getByLabelText("Лист:")).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByLabelText("Тип:")).toHaveValue("");
    });
    expect(screen.getByLabelText("Переплёт:")).toHaveValue("");
    expect(screen.queryByLabelText("Сторона:")).not.toBeInTheDocument();

    await userEvent.clear(screen.getByLabelText("Тираж:"));
    await userEvent.type(screen.getByLabelText("Тираж:"), "10");
    await userEvent.clear(screen.getByLabelText("Ширина:"));
    await userEvent.type(screen.getByLabelText("Ширина:"), "90");
    await userEvent.clear(screen.getByLabelText("Высота:"));
    await userEvent.type(screen.getByLabelText("Высота:"), "50");
    await fillMandatoryPrintAndCut();

    await waitFor(() => {
      expect(screen.getByRole("status")).toHaveTextContent("Счёт...");
    });
    expect(screen.getByRole("button", { name: "Сохранить" })).toBeDisabled();

    resolveQuote();
    const quoteCall = global.fetch.mock.calls.find(
      ([u]) => u === "/api/orders/quote",
    );
    expect(quoteCall).toBeDefined();
    expect(quoteCall[0]).toBe("/api/orders/quote");
    const quoteBody = quotePostBody(global.fetch);
    expect(quoteBody.product?.binding).toBeUndefined();

    await waitFor(() => {
      expect(screen.getByText("Цена изделия")).toBeInTheDocument();
    });
    expect(screen.getByText("Цена тиража")).toBeInTheDocument();
    expect(screen.getByText("Прибыль")).toBeInTheDocument();
    expect(screen.getByText("Часть 1: на листе")).toBeInTheDocument();
    expect(screen.getByText("8")).toBeInTheDocument();
  });

  it("should show the saved order id when the user saves", async () => {
    global.fetch = jest.fn((url, options) => {
      if (url === "/api/orders" && options?.method === "POST") {
        return jsonResponse({ id: 15 });
      }
      return stubCatalogFetch()(url, options);
    });

    const onSaved = jest.fn();
    renderWithToken(<Calculator onSaved={onSaved} />);
    await waitForCatalogs();
    await waitForCalculatorReady();

    await userEvent.clear(screen.getByLabelText("Тираж:"));
    await userEvent.type(screen.getByLabelText("Тираж:"), "10");
    await userEvent.clear(screen.getByLabelText("Ширина:"));
    await userEvent.type(screen.getByLabelText("Ширина:"), "90");
    await userEvent.clear(screen.getByLabelText("Высота:"));
    await userEvent.type(screen.getByLabelText("Высота:"), "50");
    await fillMandatoryPrintAndCut();

    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Сохранить" })).toBeEnabled();
    });

    await userEvent.click(screen.getByRole("button", { name: "Сохранить" }));

    await waitFor(() => {
      expect(screen.getByRole("status")).toHaveTextContent("Заказ сохранён: 15");
    });
    expect(onSaved).toHaveBeenCalledWith(15);
  });

  it("should offer only press operators in a print operation", async () => {
    global.fetch = stubCatalogFetch();
    renderWithToken(<Calculator />);
    await waitForCatalogs();
    await waitForCalculatorReady();

    await waitFor(() => {
      const printRegion = screen.getByRole("region", { name: /Печать/i });
      expect(within(printRegion).getByLabelText("Принтер:")).toHaveValue("1");
      expect(within(printRegion).getByLabelText("печатник:")).toHaveValue("4");
    });

    const operatorSelect = within(
      screen.getByRole("region", { name: /Печать/i }),
    ).getByLabelText("печатник:");
    const options = within(operatorSelect).getAllByRole("option");
    const labels = options.map((o) => o.textContent);

    expect(labels.some((t) => t === "№ 4" || t.startsWith("№ 4,"))).toBe(true);
    expect(labels.some((t) => t.includes("№ 5,"))).toBe(false);
    expect(
      screen.queryByRole("button", { name: /создать|добавить.*принтер|оператор/i }),
    ).not.toBeInTheDocument();
  });

  it("should show film on the part card and printer without a toggle", async () => {
    global.fetch = stubCatalogFetch();
    renderWithToken(<Calculator />);
    await waitForCatalogs();
    await waitForCalculatorReady();

    await waitFor(() => {
      expect(screen.getByLabelText("Тип:")).toBeInTheDocument();
    });
    expect(screen.getByLabelText("Лист:")).toBeInTheDocument();
    expect(screen.queryByLabelText("Плёнка:")).not.toBeInTheDocument();
    expect(screen.getByLabelText("Принтер:")).toBeInTheDocument();

    await userEvent.selectOptions(screen.getByLabelText("Ламинация:"), "ONE_ZERO");

    const section = blockSection(1);
    const density = section.querySelector('[id$="-paper-density-filter"]');
    const sheet = section.querySelector('[id$="-paper-sheet"]');
    const filmKind = section.querySelector('[id$="-film-kind"]');
    const filmCoating = section.querySelector('[id$="-film-coating"]');
    const filmDensity = section.querySelector('[id$="-film-density"]');
    const film = section.querySelector('[id$="-film"]');
    const paperColumn = density.closest(".right");
    expect(filmKind.closest(".right")).toBe(paperColumn);
    expect(filmCoating.closest(".right")).toBe(paperColumn);
    expect(filmDensity.closest(".right")).toBe(paperColumn);
    expect(
      density.compareDocumentPosition(filmKind) &
        Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();
    expect(
      filmKind.compareDocumentPosition(filmCoating) &
        Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();
    expect(
      filmCoating.compareDocumentPosition(filmDensity) &
        Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();
    expect(
      sheet.compareDocumentPosition(film) & Node.DOCUMENT_POSITION_FOLLOWING,
    ).toBeTruthy();
    expect(screen.getByLabelText("Принтер:")).toBeInTheDocument();
    expect(
      within(screen.getByRole("region", { name: "Ламинация" })).queryByLabelText(
        "Плёнка:",
      ),
    ).not.toBeInTheDocument();
  });

  it("should show the server detail when the quote is rejected", async () => {
    const initialReport = toOrderReport({
      product_price: "1.00",
      order_price: "10.00",
      income: "2.00",
      impositions: [3],
    });

    global.fetch = jest.fn((url, options) => {
      if (url === "/api/orders/quote" && options?.method === "POST") {
        return jsonResponse(
          { detail: "body.count: Input should be a valid integer" },
          422,
        );
      }
      return stubCatalogFetch()(url, options);
    });

    renderWithToken(<Calculator initialReport={initialReport} />);
    await waitForCatalogs();
    await waitForCalculatorReady();

    await waitFor(() => {
      expect(screen.getByLabelText("Тип:")).toHaveValue("");
    });
    await userEvent.clear(screen.getByLabelText("Тираж:"));
    await userEvent.type(screen.getByLabelText("Тираж:"), "10");
    await userEvent.clear(screen.getByLabelText("Ширина:"));
    await userEvent.type(screen.getByLabelText("Ширина:"), "90");
    await userEvent.clear(screen.getByLabelText("Высота:"));
    await userEvent.type(screen.getByLabelText("Высота:"), "50");
    await fillMandatoryPrintAndCut();

    await waitFor(() => {
      expect(screen.getByRole("alert")).toHaveTextContent(
        "body.count: Input should be a valid integer",
      );
    });
    expect(screen.queryByText("Цена изделия")).not.toBeInTheDocument();
  });

  it("should load the order form when the user picks a preset", async () => {
    global.fetch = jest.fn((url, options) => {
      if (url === "/api/references") {
        return jsonResponse([
          { name: "Визитки", description: "стандарт", order_id: 42 },
        ]);
      }
      if (url === "/api/orders/42") {
        return jsonResponse(ORDER_DTO);
      }
      return stubCatalogFetch()(url, options);
    });

    renderWithToken(<Calculator />);
    await waitForCatalogs();
    await waitForCalculatorReady();

    await waitFor(() => {
      expect(screen.getByLabelText("Пресет:")).toBeInTheDocument();
    });

    await userEvent.selectOptions(screen.getByLabelText("Пресет:"), "42");

    await waitFor(() => {
      expect(screen.getByLabelText("Тираж:")).toHaveValue(100);
    });
    expect(screen.getByLabelText("Описание:")).toHaveValue("Тестовый заказ");
    expect(screen.getByLabelText("Наценка:")).toHaveValue(30);
    expect(screen.getByLabelText("Ширина:")).toHaveValue(90);
    expect(screen.getByLabelText("Высота:")).toHaveValue(50);
  });

  it("should not offer calculate, delay, accept, or update", async () => {
    global.fetch = stubCatalogFetch();
    renderWithToken(<Calculator />);
    await waitForCatalogs();
    await waitForCalculatorReady();

    expect(
      screen.queryByRole("button", { name: "Рассчитать" }),
    ).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Отложить" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "В работу" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Обновить" })).not.toBeInTheDocument();
  });

  it("should not fetch catalogs when catalogLoadState is passed from App", async () => {
    const catalogLoadState = {
      status: "success",
      catalogs: {
        printers: [PRINTER],
        laminators: [],
        cutters: [CUTTER],
        pressOperators: [PRESS_OPERATOR],
        laminatorOperators: [LAMINATOR_OPERATOR],
        cutterOperators: [CUTTER_OPERATOR],
        dieCutOperators: [],
        sheets: [
          {
            id: 1,
            paper: {
              name: "A",
              density: 150,
              thickness: 1,
              price_per_kilo: "80",
            },
            format: { name: "SRA3", width: 320, height: 450 },
          },
        ],
        films: [],
      },
      errors: {},
      message: null,
    };

    global.fetch = jest.fn((url, options) => {
      if (url === "/auth/me") {
        return jsonResponse({ role: "engineer" });
      }
      if (url === "/api/references") {
        return jsonResponse([]);
      }
      if (url === "/api/base-markups") {
        return jsonResponse(DEFAULT_BASE_MARKUPS_BODY);
      }
      return jsonResponse({}, 404);
    });

    renderWithToken(<Calculator catalogLoadState={catalogLoadState} />);
    await waitForCalculatorReady();

    await waitFor(() => {
      expect(screen.getByLabelText("Тип:")).toHaveValue("");
    });
    expect(screen.getByLabelText("Лист:")).toBeInTheDocument();

    const catalogUrls = [
      "/api/equipment/printers",
      "/api/equipment/laminators",
      "/api/equipment/cutters",
      "/api/staff/press-operators",
      "/api/staff/laminator-operators",
      "/api/staff/cutter-operators",
      "/api/staff/die-cut-operators",
      "/api/materials/sheets",
      "/api/materials/films",
      "/api/materials/springs",
      "/api/edges",
      "/api/chroma",
    ];
    for (const url of catalogUrls) {
      expect(global.fetch).not.toHaveBeenCalledWith(
        url,
        expect.objectContaining({ method: "GET" }),
      );
    }
  });

  describe("binding", () => {
    it("should keep staple binding fields empty in missing labels and skip quote", async () => {
      global.fetch = jest.fn((url, options) => {
        if (url === "/api/orders/quote" && options?.method === "POST") {
          return jsonResponse(QUOTE_REPORT_RAW);
        }
        return stubCatalogFetch()(url, options);
      });

      renderWithToken(<Calculator />);
      await waitForCatalogs();
      await waitForCalculatorReady();

      await waitFor(() => {
        expect(screen.getByLabelText("Переплёт:")).toHaveValue("");
      });
      expect(screen.getByRole("button", { name: "Сохранить" })).toBeDisabled();

      await userEvent.selectOptions(screen.getByLabelText("Переплёт:"), "STAPLE");
      expect(screen.getByLabelText("Сторона:")).toBeInTheDocument();
      expect(
        document.getElementById("calculator-binding-staple-count"),
      ).toBeInTheDocument();
      expect(screen.getByLabelText("Скоба:")).toBeInTheDocument();
      expect(screen.getByLabelText("Станок:")).toBeInTheDocument();
      expect(
        document.getElementById("calculator-binding-staple-operator"),
      ).toBeInTheDocument();
      expect(screen.queryByLabelText("Зарплата:")).not.toBeInTheDocument();
      expect(screen.queryByLabelText("Цена материала:")).not.toBeInTheDocument();
      expect(screen.queryByLabelText("Пружина:")).not.toBeInTheDocument();
      expect(screen.queryByLabelText("Пружин:")).not.toBeInTheDocument();

      await userEvent.clear(screen.getByLabelText("Тираж:"));
      await userEvent.type(screen.getByLabelText("Тираж:"), "10");
      await userEvent.clear(screen.getByLabelText("Ширина:"));
      await userEvent.type(screen.getByLabelText("Ширина:"), "90");
      await userEvent.clear(screen.getByLabelText("Высота:"));
      await userEvent.type(screen.getByLabelText("Высота:"), "50");
      await fillMandatoryPrintAndCut();

      await waitFor(() => {
        const labels = missingFieldLabels();
        expect(labels).toEqual(
          expect.arrayContaining([
            "Переплёт: Сторона",
            "Переплёт: Скоба",
            "Переплёт: Станок",
            "Переплёт: Оператор",
            "Переплёт: Количество скоб",
          ]),
        );
      });
      expect(screen.getByRole("button", { name: "Сохранить" })).toBeDisabled();

      await new Promise((r) => setTimeout(r, 400));
      expect(quotePostBody(global.fetch)).toBeUndefined();
    });

    it("should quote spiral binding without material price", async () => {
      let resolveQuote;
      const quotePending = new Promise((resolve) => {
        resolveQuote = resolve;
      });

      global.fetch = jest.fn((url, options) => {
        if (url === "/api/orders/quote" && options?.method === "POST") {
          return quotePending.then(() => jsonResponse(QUOTE_REPORT_RAW));
        }
        return stubCatalogFetch({
          springs: SAMPLE_SPRINGS,
          spiralOperators: [SPIRAL_OPERATOR],
          spiralBinders: [SPIRAL_BINDER],
        })(url, options);
      });

      renderWithToken(<Calculator />);
      await waitForCatalogs();
      await waitForCalculatorReady();
      await waitFor(() => {
        expect(
          within(screen.getByLabelText("Цветность:")).getByRole("option", {
            name: "4+4",
          }),
        ).toBeInTheDocument();
      });

      await userEvent.selectOptions(screen.getByLabelText("Переплёт:"), "SPIRAL");
      await waitFor(() => {
        expect(screen.getByLabelText("Пружина:")).toHaveValue("7");
      });
      await waitFor(() => {
        expect(screen.getByLabelText("Станок:")).toHaveValue("9");
      });
      await waitFor(() => {
        expect(
          document.getElementById("calculator-binding-spiral-operator"),
        ).toHaveValue("8");
      });
      expect(screen.queryByLabelText("Цена материала:")).not.toBeInTheDocument();
      expect(screen.queryByLabelText("Зарплата:")).not.toBeInTheDocument();

      await userEvent.selectOptions(screen.getByLabelText("Сторона:"), "SHORT");
      expect(
        document.getElementById("calculator-binding-spiral-count"),
      ).toBeInTheDocument();
      await userEvent.clear(screen.getByLabelText("Пружин:"));
      await userEvent.type(screen.getByLabelText("Пружин:"), "3");

      await userEvent.clear(screen.getByLabelText("Тираж:"));
      await userEvent.type(screen.getByLabelText("Тираж:"), "10");
      await userEvent.clear(screen.getByLabelText("Ширина:"));
      await userEvent.type(screen.getByLabelText("Ширина:"), "90");
      await userEvent.clear(screen.getByLabelText("Высота:"));
      await userEvent.type(screen.getByLabelText("Высота:"), "50");
      await fillMandatoryPrintAndCut();

      await waitFor(() => {
        expect(screen.getByRole("status")).toHaveTextContent("Счёт...");
      });

      resolveQuote();
      await waitFor(() => {
        expect(screen.getByText("Цена изделия")).toBeInTheDocument();
      });

      const binding = quotePostBody(global.fetch)?.product?.binding;
      expect(binding).toEqual(
        expect.objectContaining({
          type: "SPIRAL",
          side: "SHORT",
          spring_id: 7,
          spiral_operator_id: 8,
          spiral_binder_id: 9,
          spring_count: 3,
        }),
      );
      expect(binding).not.toHaveProperty("material_price");
      expect(binding).not.toHaveProperty("salary");
    });

    it("should keep spiral spring count empty in missing labels and skip quote", async () => {
      global.fetch = jest.fn((url, options) => {
        if (url === "/api/orders/quote" && options?.method === "POST") {
          return jsonResponse(QUOTE_REPORT_RAW);
        }
        return stubCatalogFetch({
          springs: SAMPLE_SPRINGS,
          spiralOperators: [SPIRAL_OPERATOR],
          spiralBinders: [SPIRAL_BINDER],
        })(url, options);
      });

      renderWithToken(<Calculator />);
      await waitForCatalogs();
      await waitForCalculatorReady();

      await userEvent.selectOptions(screen.getByLabelText("Переплёт:"), "SPIRAL");
      await waitFor(() => {
        expect(screen.getByLabelText("Пружина:")).toHaveValue("7");
      });
      await userEvent.selectOptions(screen.getByLabelText("Сторона:"), "SHORT");

      await userEvent.clear(screen.getByLabelText("Тираж:"));
      await userEvent.type(screen.getByLabelText("Тираж:"), "10");
      await userEvent.clear(screen.getByLabelText("Ширина:"));
      await userEvent.type(screen.getByLabelText("Ширина:"), "90");
      await userEvent.clear(screen.getByLabelText("Высота:"));
      await userEvent.type(screen.getByLabelText("Высота:"), "50");
      await fillMandatoryPrintAndCut();

      await waitFor(() => {
        const labels = missingFieldLabels();
        expect(labels).toEqual(
          expect.arrayContaining(["Переплёт: Количество пружин"]),
        );
      });
      expect(screen.getByRole("button", { name: "Сохранить" })).toBeDisabled();

      await new Promise((r) => setTimeout(r, 400));
      expect(quotePostBody(global.fetch)).toBeUndefined();
    });
  });

  describe("paper sheet filters", () => {
    async function renderWithFilterSheets() {
      global.fetch = stubCatalogFetch({ sheets: FILTER_TEST_SHEETS });
      renderWithToken(<Calculator />);
      await waitForCatalogs();
      await waitForCalculatorReady();
    }

    it("should show the press sheet for engineer without a toggle", async () => {
      await renderWithFilterSheets();

      await waitFor(() => {
        expect(screen.getByLabelText("Тип:")).toBeInTheDocument();
      });
      expect(screen.getByLabelText("Лист:")).toBeInTheDocument();
    });

    it("should leave the press sheet empty on a new order", async () => {
      await renderWithFilterSheets();
      const section = blockSection(1);

      expect(within(section).getByLabelText("Лист:")).toHaveValue("");
    });

    it("should select the first matching press sheet when type and density are set", async () => {
      await renderWithFilterSheets();

      const section = blockSection(1);
      await selectTypeAndDensity(section, "офсет", "80");

      expect(within(section).getByLabelText("Лист:")).toHaveValue("1");
    });

    it("should list only sheets of the selected type and density", async () => {
      await renderWithFilterSheets();

      const section = blockSection(1);
      await selectTypeAndDensity(section, "офсет", "80");

      const sheetSelect = within(section).getByLabelText("Лист:");
      await waitFor(() => {
        const optionValues = within(sheetSelect)
          .getAllByRole("option")
          .map((o) => o.value);
        expect(optionValues).toHaveLength(3);
        expect(optionValues).toEqual(expect.arrayContaining(["", "1", "4"]));
      });
    });

    it("should pick the first press sheet of the new type when the current sheet does not match", async () => {
      await renderWithFilterSheets();

      const section = blockSection(1);
      await selectTypeAndDensity(section, "офсет", "80");
      await selectPressSheet(section, "1");
      expect(within(section).getByLabelText("Лист:")).toHaveValue("1");

      await userEvent.selectOptions(
        within(section).getByLabelText("Тип:"),
        "мелованная",
      );

      expect(within(section).getByLabelText("Лист:")).toHaveValue("5");
    });

    it("should clear type when the new density does not have it", async () => {
      await renderWithFilterSheets();

      const section = blockSection(1);
      await selectTypeAndDensity(section, "офсет", "80");
      await userEvent.selectOptions(
        within(section).getByLabelText("Плотность:"),
        "150",
      );

      expect(within(section).getByLabelText("Тип:")).toHaveValue("");
    });

    it("should keep paper type independent across blocks", async () => {
      await renderWithFilterSheets();

      await userEvent.click(screen.getByRole("button", { name: "+ Часть" }));

      const section1 = blockSection(1);
      const section2 = blockSection(2);

      await userEvent.selectOptions(
        within(section1).getByLabelText("Плотность:"),
        "80",
      );
      await userEvent.selectOptions(
        within(section1).getByLabelText("Тип:"),
        "офсет",
      );

      expect(within(section2).getByLabelText("Плотность:")).toHaveValue("");
      expect(within(section2).getByLabelText("Тип:")).toHaveValue("");
    });
  });

  describe("base markups seeding", () => {
    it("should seed order and binding markups from GET defaults", async () => {
      global.fetch = stubCatalogFetch({ baseMarkups: SEED_BASE_MARKUPS });
      renderWithToken(<Calculator />);
      await waitForCatalogs();
      await waitForCalculatorReady();
      await waitForBaseMarkupsSeeded(10);

      await userEvent.selectOptions(screen.getByLabelText("Переплёт:"), "STAPLE");
      expect(bindingMarkupField()).toHaveValue(20);
    });

    it("should seed additional work markup from GET works default", async () => {
      global.fetch = stubCatalogFetch({ baseMarkups: SEED_BASE_MARKUPS });
      renderWithToken(<Calculator />);
      await waitForCatalogs();
      await waitForCalculatorReady();
      await waitForBaseMarkupsSeeded(10);

      await userEvent.click(screen.getByRole("button", { name: "+ Работа" }));

      await waitFor(() => {
        expect(document.querySelector('[id$="-work-markup"]')).toHaveValue(30);
      });
    });

    it("should not overwrite markups already on initialForm when GET returns other defaults", async () => {
      const initialForm = emptyCalculatorForm();
      initialForm.partsMarkup = "55";
      initialForm.bindingMarkup = "66";

      global.fetch = stubCatalogFetch({ baseMarkups: SEED_BASE_MARKUPS });
      renderWithToken(<Calculator initialForm={initialForm} editingOrderId={42} />);
      await waitForCatalogs();
      await waitForCalculatorReady();

      await waitFor(() => {
        expect(global.fetch).toHaveBeenCalledWith(
          "/api/base-markups",
          expect.objectContaining({ method: "GET" }),
        );
      });

      expect(orderPartsMarkupField()).toHaveValue(55);

      await userEvent.selectOptions(screen.getByLabelText("Переплёт:"), "STAPLE");
      expect(bindingMarkupField()).toHaveValue(66);
    });

    it("should reset binding markup to snapshot Переплёт when binding type is cleared", async () => {
      global.fetch = stubCatalogFetch({ baseMarkups: SEED_BASE_MARKUPS });
      renderWithToken(<Calculator />);
      await waitForCatalogs();
      await waitForCalculatorReady();
      await waitForBaseMarkupsSeeded(10);

      await userEvent.selectOptions(screen.getByLabelText("Переплёт:"), "STAPLE");
      expect(bindingMarkupField()).toHaveValue(20);

      await userEvent.clear(bindingMarkupField());
      await userEvent.type(bindingMarkupField(), "99");
      expect(bindingMarkupField()).toHaveValue(99);

      await userEvent.selectOptions(screen.getByLabelText("Переплёт:"), "");
      await userEvent.selectOptions(screen.getByLabelText("Переплёт:"), "STAPLE");
      expect(bindingMarkupField()).toHaveValue(20);
    });
  });

  describe("by user role", () => {
    it("should hide equipment fields for sales-manager and quote with catalog defaults", async () => {
      global.fetch = jest.fn((url, options) => {
        if (url === "/api/orders/quote" && options?.method === "POST") {
          return jsonResponse(QUOTE_REPORT_RAW);
        }
        return stubCatalogFetch({ authMe: { role: "sales-manager" } })(
          url,
          options,
        );
      });

      renderWithToken(<Calculator />);
      await waitForCatalogs();
      await waitForCalculatorReady();

      expect(
        screen.queryByRole("button", { name: "Оборудование" }),
      ).not.toBeInTheDocument();
      expect(
        screen.queryByRole("button", { name: "Подробности" }),
      ).not.toBeInTheDocument();
      expect(screen.queryByLabelText("Лист:")).not.toBeInTheDocument();
      expect(screen.queryByLabelText("Принтер:")).not.toBeInTheDocument();

      await userEvent.clear(screen.getByLabelText("Тираж:"));
      await userEvent.type(screen.getByLabelText("Тираж:"), "10");
      await userEvent.clear(screen.getByLabelText("Ширина:"));
      await userEvent.type(screen.getByLabelText("Ширина:"), "90");
      await userEvent.clear(screen.getByLabelText("Высота:"));
      await userEvent.type(screen.getByLabelText("Высота:"), "50");
      await userEvent.clear(screen.getByLabelText("Наценка:"));
      await userEvent.type(screen.getByLabelText("Наценка:"), "30");
      await fillMandatoryVisibleBlockFields();

      await waitFor(() => {
        expect(quotePostBody(global.fetch)).toBeDefined();
      });
      const quoteBody = quotePostBody(global.fetch);
      expect(quoteBody.product.blocks[0].print).toEqual(
        expect.objectContaining({ printer_id: 1, operator_id: 4 }),
      );
    });

    it("should keep hidden equipment and binding ids on save for sales-manager", async () => {
      const initialForm = emptyCalculatorForm();
      initialForm.count = "10";
      initialForm.partsMarkup = "30";
      initialForm.blocks[0] = {
        ...emptyBlock(),
        count: "1",
        paperType: "A",
        paperDensity: "150",
        pressSheet: {
          id: "1",
          paper: {
            name: "A",
            density: "150",
            thickness: "1",
            price_per_kilo: "1",
          },
          format: { name: "SRA3", width: "320", height: "450" },
        },
        target: { name: "", width: "90", height: "50" },
        print: { printerId: "1", operatorId: "4" },
        cut: { cutterId: "2", operatorId: "6" },
        cyan: "200",
        magenta: "200",
        yellow: "200",
        black: "200",
        chromaName: "4+4",
        chromaManual: false,
      };
      initialForm.binding = {
        ...initialForm.binding,
        type: "SPIRAL",
        side: "SHORT",
        springId: "7",
        spiralOperatorId: "8",
        spiralBinderId: "9",
        springCount: "1",
        bindingMarkup: "80",
      };
      initialForm.bindingMarkup = "80";

      let saveBody;
      global.fetch = jest.fn((url, options) => {
        if (url === "/api/orders" && options?.method === "POST") {
          saveBody = JSON.parse(options.body);
          return jsonResponse({ id: 20 });
        }
        if (url === "/api/orders/quote" && options?.method === "POST") {
          return jsonResponse(QUOTE_REPORT_RAW);
        }
        return stubCatalogFetch({
          authMe: { role: "sales-manager" },
          springs: SAMPLE_SPRINGS,
          spiralOperators: [SPIRAL_OPERATOR],
          spiralBinders: [SPIRAL_BINDER],
        })(url, options);
      });

      renderWithToken(<Calculator initialForm={initialForm} />);
      await waitForCatalogs();
      await waitForCalculatorReady();

      await waitFor(() => {
        expect(screen.getByRole("button", { name: "Сохранить" })).toBeEnabled();
      });
      await userEvent.click(screen.getByRole("button", { name: "Сохранить" }));

      await waitFor(() => {
        expect(saveBody).toBeDefined();
      });
      expect(saveBody.product.blocks[0].print).toEqual(
        expect.objectContaining({ printer_id: 1, operator_id: 4 }),
      );
      expect(saveBody.product.binding).toEqual(
        expect.objectContaining({
          spiral_operator_id: 8,
          spring_count: 1,
        }),
      );
    });

    it("should show unknown role alert and hide calculator fields when /auth/me is 403", async () => {
      global.fetch = stubCatalogFetch({
        authMe: {
          status: 403,
          detail: "Неизвестная роль пользователя",
        },
      });

      renderWithToken(<Calculator />);
      await waitForCatalogs();

      await waitFor(() => {
        expect(screen.getByRole("alert")).toHaveTextContent(
          "Неизвестная роль пользователя",
        );
      });
      expect(screen.queryByLabelText("Тираж:")).not.toBeInTheDocument();
      expect(screen.queryByLabelText("Принтер:")).not.toBeInTheDocument();
    });
  });
});
