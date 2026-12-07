import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { formatMoney } from "../../lib/format-money";
import ReferenceValues from "./reference-values";
import ReferencesEquipment from "./references-equipment";
import ReferencesMaterials from "./references-materials";
import ReferencesStaff from "./references-staff";
import { jsonResponse } from "../../test-utils/json-response";
import { CatalogProvider } from "../../hooks/useCatalogs";
import { renderWithToken } from "../../test-utils/render-with-token";

function renderPage(ui, options) {
  return renderWithToken(<CatalogProvider>{ui}</CatalogProvider>, options);
}

function empty204Response() {
  return Promise.resolve({
    ok: true,
    status: 204,
    json: async () => {
      throw new Error("no body");
    },
  });
}

const CATALOG_GET_PATHS = [
  "/api/equipment/printers",
  "/api/equipment/laminators",
  "/api/equipment/cutters",
  "/api/equipment/staple-binders",
  "/api/equipment/glue-binders",
  "/api/equipment/spiral-binders",
  "/api/staff/press-operators",
  "/api/staff/laminator-operators",
  "/api/staff/cutter-operators",
  "/api/staff/die-cut-operators",
  "/api/staff/staple-operators",
  "/api/staff/glue-operators",
  "/api/staff/spiral-operators",
  "/api/materials/sheets",
  "/api/materials/films",
  "/api/materials/staples",
  "/api/materials/glues",
  "/api/materials/springs",
  "/api/edges",
  "/api/chroma",
  "/api/formats",
  "/api/coatings",
];

function catalogGets(body = []) {
  return (url) => {
    if (CATALOG_GET_PATHS.includes(url)) {
      return jsonResponse(body);
    }
    return null;
  };
}

const DEFAULT_BASE_MARKUPS_BODY = {
  parts_markup: 80,
  binding_markup: 80,
  additional_work_markup: 80,
};

function baseMarkupsGet(body = DEFAULT_BASE_MARKUPS_BODY) {
  return (url, options) => {
    if (url === "/api/base-markups" && (!options?.method || options.method === "GET")) {
      return jsonResponse(body);
    }
    return null;
  };
}

function markupSection() {
  return screen.getByRole("heading", { name: "Наценка" }).closest("section");
}

function templateBlock() {
  return screen.getByLabelText("Имя:").parentElement.parentElement.parentElement
    .parentElement;
}

function templateTable() {
  return screen
    .getByRole("columnheader", { name: "Имя" })
    .closest("table");
}

describe("Reference pages", () => {
  const originalFetch = global.fetch;

  afterEach(() => {
    global.fetch = originalFetch;
    localStorage.clear();
  });

  function mockFetch(handler) {
    global.fetch = jest.fn((url, options) => {
      const catalog = catalogGets()(url);
      if (catalog) {
        return catalog;
      }
      const markups = baseMarkupsGet()(url, options);
      if (markups) {
        return markups;
      }
      return handler(url, options);
    });
  }

  it("should show name, description, and order id", async () => {
    mockFetch((url) => {
      if (url === "/api/references") {
        return jsonResponse([
          { name: "Шаблон", description: "Визитка", order_id: 3 },
        ]);
      }
      return jsonResponse({}, 404);
    });

    renderPage(<ReferenceValues />);

    await waitFor(() => {
      expect(within(templateTable()).getByText("Шаблон")).toBeInTheDocument();
    });
    expect(within(templateTable()).getByText("Визитка")).toBeInTheDocument();
    expect(within(templateTable()).getByText("3")).toBeInTheDocument();
    expect(
      screen.getByRole("columnheader", { name: "Имя" })
    ).toBeInTheDocument();
  });

  it("should clear the form and show the new row after save", async () => {
    let getCount = 0;
    mockFetch((url, options) => {
      if (url === "/api/references" && options?.method === "POST") {
        return empty204Response();
      }
      if (url === "/api/references") {
        getCount += 1;
        if (getCount === 1) {
          return jsonResponse([]);
        }
        return jsonResponse([
          { name: "Новый", description: "Описание", order_id: 5 },
        ]);
      }
      return jsonResponse({}, 404);
    });

    renderPage(<ReferenceValues />);

    await waitFor(() => {
      expect(
        screen.getByRole("columnheader", { name: "Имя" })
      ).toBeInTheDocument();
    });

    await userEvent.type(screen.getByLabelText("Имя:"), "Новый");
    await userEvent.type(screen.getByLabelText("Описание:"), "Описание");
    await userEvent.type(screen.getByLabelText("Заказ:"), "5");
    await userEvent.click(
      within(templateBlock()).getByRole("button", { name: "Сохранить" })
    );

    await waitFor(() => {
      expect(within(templateTable()).getByText("Новый")).toBeInTheDocument();
    });
    expect(screen.getByLabelText("Имя:")).toHaveValue("");
    expect(screen.getByLabelText("Описание:")).toHaveValue("");
    expect(screen.getByLabelText("Заказ:")).toHaveValue(null);
  });

  it("should show the server detail and keep the row out when the order is missing", async () => {
    mockFetch((url, options) => {
      if (url === "/api/references" && options?.method === "POST") {
        return jsonResponse({ detail: "order missing" }, 404);
      }
      if (url === "/api/references") {
        return jsonResponse([]);
      }
      return jsonResponse({}, 404);
    });

    renderPage(<ReferenceValues />);

    await waitFor(() => {
      expect(
        screen.getByRole("columnheader", { name: "Имя" })
      ).toBeInTheDocument();
    });

    await userEvent.type(screen.getByLabelText("Имя:"), "X");
    await userEvent.type(screen.getByLabelText("Описание:"), "Y");
    await userEvent.type(screen.getByLabelText("Заказ:"), "99");
    await userEvent.click(
      within(templateBlock()).getByRole("button", { name: "Сохранить" })
    );

    await waitFor(() => {
      expect(
        within(templateBlock()).getByRole("alert")
      ).toHaveTextContent("order missing");
    });
    expect(screen.getByLabelText("Заказ:")).toHaveValue(99);

    const tbody = templateTable().querySelector("tbody");
    expect(within(tbody).queryAllByRole("row")).toHaveLength(0);
  });

  it("should show values page title and template table headers", async () => {
    mockFetch((url) => {
      if (url === "/api/references") {
        return jsonResponse([]);
      }
      return jsonResponse({}, 404);
    });

    renderPage(<ReferenceValues />);

    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Значения" })).toBeInTheDocument();
    });
    expect(screen.queryByText("Справочная система")).not.toBeInTheDocument();

    await waitFor(() => {
      expect(
        within(templateTable()).getByRole("columnheader", { name: "Описание" })
      ).toBeInTheDocument();
    });

    expect(
      within(templateTable()).getByRole("columnheader", {
        name: "Заказ",
      })
    ).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Форматы" })).toBeInTheDocument();
      expect(screen.getByRole("heading", { name: "Края" })).toBeInTheDocument();
      expect(screen.getByRole("heading", { name: "Цветность" })).toBeInTheDocument();
      expect(screen.getByRole("heading", { name: "Покрытия" })).toBeInTheDocument();
    });
  });

  it("should show all catalog titles on split reference pages", async () => {
    mockFetch((url) => {
      if (url === "/api/references") {
        return jsonResponse([]);
      }
      return jsonResponse({}, 404);
    });

    const { unmount: unmountEquipment } = renderPage(
      <ReferencesEquipment />
    );
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Оборудование" })).toBeInTheDocument();
    });
    for (const title of [
      "Принтеры",
      "Ламинаторы",
      "Резаки",
      "Степлер",
      "КБС",
      "Брошюровщик",
    ]) {
      expect(screen.getByRole("heading", { name: title })).toBeInTheDocument();
    }
    unmountEquipment();

    const { unmount: unmountStaff } = renderPage(<ReferencesStaff />);
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Персонал" })).toBeInTheDocument();
    });
    for (const title of [
      "Печатники",
      "Ламинация",
      "Рез",
      "Высечка",
      "Степлер",
      "КБС",
      "Брошюровщик",
    ]) {
      expect(screen.getByRole("heading", { name: title })).toBeInTheDocument();
    }
    unmountStaff();

    renderPage(<ReferencesMaterials />);
    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Материалы" })).toBeInTheDocument();
    });
    for (const title of ["Листы", "Плёнки", "Скобы", "Клей", "Пружины"]) {
      expect(screen.getByRole("heading", { name: title })).toBeInTheDocument();
    }
    expect(screen.queryByRole("heading", { name: "Края" })).not.toBeInTheDocument();
  });

  it("should create a printer and show 409 on duplicate id", async () => {
    let printerGets = 0;
    let postCount = 0;

    global.fetch = jest.fn((url, options) => {
      if (url === "/api/references") {
        return jsonResponse([]);
      }
      if (url === "/api/equipment/printers" && options?.method === "POST") {
        postCount += 1;
        if (postCount === 1) {
          return jsonResponse({ id: 7 });
        }
        return jsonResponse({ detail: "printer exists" }, 409);
      }
      if (url === "/api/equipment/printers") {
        printerGets += 1;
        if (printerGets <= 1) {
          return jsonResponse([]);
        }
        return jsonResponse([
          {
            id: 7,
            name: "Тест",
            startup: "100",
            cyan: "1.5",
            magenta: "2",
            yellow: "3",
            black: "4",
          },
        ]);
      }
      const catalog = catalogGets()(url);
      if (catalog) {
        return catalog;
      }
      return jsonResponse({}, 404);
    });

    renderPage(<ReferencesEquipment />);

    const region = await screen.findByRole("region", { name: "Принтеры" });

    await userEvent.type(within(region).getByLabelText("Название:"), "Тест");
    await userEvent.type(within(region).getByLabelText("Запуск:"), "100");
    await userEvent.type(within(region).getByLabelText("C:"), "1.5");
    await userEvent.type(within(region).getByLabelText("M:"), "2");
    await userEvent.type(within(region).getByLabelText("Y:"), "3");
    await userEvent.type(within(region).getByLabelText("K:"), "4");
    await userEvent.click(
      within(region).getByRole("button", { name: "Сохранить" })
    );

    await waitFor(() => {
      const postCall = global.fetch.mock.calls.find(
        ([u, o]) => u === "/api/equipment/printers" && o?.method === "POST"
      );
      expect(postCall).toBeDefined();
      expect(JSON.parse(postCall[1].body)).toEqual({
        name: "Тест",
        startup: "100",
        cyan: "1.5",
        magenta: "2",
        yellow: "3",
        black: "4",
      });
    });

    await waitFor(() => {
      expect(within(region).getByText("7")).toBeInTheDocument();
      expect(within(region).getByText(formatMoney("100"))).toBeInTheDocument();
    });

    await userEvent.type(within(region).getByLabelText("Название:"), "Тест");
    await userEvent.type(within(region).getByLabelText("Запуск:"), "100");
    await userEvent.type(within(region).getByLabelText("C:"), "1.5");
    await userEvent.type(within(region).getByLabelText("M:"), "2");
    await userEvent.type(within(region).getByLabelText("Y:"), "3");
    await userEvent.type(within(region).getByLabelText("K:"), "4");
    await userEvent.click(
      within(region).getByRole("button", { name: "Сохранить" })
    );

    await waitFor(() => {
      expect(within(region).getByRole("alert")).toHaveTextContent(
        "printer exists"
      );
    });
  });

  it("should create a sheet, replace a film, and cancel edit without PUT", async () => {
    let sheetGets = 0;

    global.fetch = jest.fn((url, options) => {
      if (url === "/api/references") {
        return jsonResponse([]);
      }
      if (url === "/api/materials/sheets" && options?.method === "POST") {
        return jsonResponse({ id: 1 });
      }
      if (url === "/api/materials/sheets") {
        sheetGets += 1;
        if (sheetGets <= 1) {
          return jsonResponse([]);
        }
        return jsonResponse([
          {
            id: 9,
            paper: {
              name: "Офсет",
              density: 80,
              thickness: 1,
              price_per_kilo: "90",
            },
            format: { name: "SRA3", width: 320, height: 450 },
          },
        ]);
      }
      if (
        url === "/api/materials/films/2" &&
        options?.method === "PUT"
      ) {
        return empty204Response();
      }
      if (url === "/api/coatings") {
        return jsonResponse([{ name: "Матовая" }, { name: "Глянцевая" }]);
      }
      if (url === "/api/materials/films") {
        return jsonResponse([
          {
            id: 2,
            name: "Матовая",
            kind: "ROLL",
            price: "30",
            density: 50,
            coating: { name: "Матовая" },
          },
        ]);
      }
      const catalog = catalogGets()(url);
      if (catalog) {
        return catalog;
      }
      return jsonResponse({}, 404);
    });

    renderPage(<ReferencesMaterials />);

    const sheets = await screen.findByRole("region", { name: "Листы" });
    expect(
      await within(sheets).findByRole("columnheader", { name: "Бумага" }),
    ).toBeInTheDocument();
    expect(
      within(sheets).getByRole("columnheader", { name: "Формат листа" }),
    ).toBeInTheDocument();
    const films = screen.getByRole("region", { name: "Плёнки" });

    const paperFieldset = within(sheets).getByRole("group", {
      name: "Бумага",
    });
    await userEvent.type(within(paperFieldset).getByLabelText("Название:"), "Офсет");
    await userEvent.type(within(paperFieldset).getByLabelText("Плотность:"), "80");
    await userEvent.type(within(paperFieldset).getByLabelText("Толщина:"), "1");
    await userEvent.type(within(paperFieldset).getByLabelText("Цена за кг:"), "90");
    const formatFieldset = within(sheets).getByRole("group", {
      name: "Формат листа",
    });
    await userEvent.type(within(formatFieldset).getByLabelText("Название:"), "SRA3");
    await userEvent.type(within(formatFieldset).getByLabelText("Ширина:"), "320");
    await userEvent.type(within(formatFieldset).getByLabelText("Высота:"), "450");
    await userEvent.click(
      within(sheets).getByRole("button", { name: "Сохранить" })
    );

    await waitFor(() => {
      const postCall = global.fetch.mock.calls.find(
        ([u, o]) => u === "/api/materials/sheets" && o?.method === "POST"
      );
      const body = JSON.parse(postCall[1].body);
      expect(body).toEqual({
        paper: {
          name: "Офсет",
          density: 80,
          thickness: 1,
          price_per_kilo: "90",
        },
        format: { name: "SRA3", height: 450, width: 320 },
      });
      expect(body).not.toHaveProperty("id");
    });

    await waitFor(() => {
      expect(within(sheets).getByText("9")).toBeInTheDocument();
    });

    await waitFor(() => {
      const filmTable = within(films).getByRole("table");
      expect(
        within(filmTable).getByRole("columnheader", { name: "Покрытие" }),
      ).toBeInTheDocument();
      const [, dataRow] = within(filmTable).getAllByRole("row");
      expect(within(dataRow).getAllByText("Матовая")).toHaveLength(2);
    });

    await userEvent.click(within(films).getByRole("button", { name: "Изменить" }));
    await userEvent.clear(within(films).getByLabelText("Цена:"));
    await userEvent.type(within(films).getByLabelText("Цена:"), "35");
    await userEvent.click(
      within(films).getByRole("button", { name: "Сохранить" })
    );

    await waitFor(() => {
      const putCall = global.fetch.mock.calls.find(
        ([u, o]) => u === "/api/materials/films/2" && o?.method === "PUT",
      );
      expect(putCall).toBeDefined();
      expect(JSON.parse(putCall[1].body)).toEqual({
        name: "Матовая",
        kind: "ROLL",
        price: "35",
        density: 50,
        coating: { name: "Матовая" },
      });
    });

    await userEvent.click(within(films).getByRole("button", { name: "Изменить" }));
    await userEvent.type(within(films).getByLabelText("Название:"), "X");
    await userEvent.click(within(films).getByRole("button", { name: "Отмена" }));

    expect(
      global.fetch.mock.calls.filter(
        ([u, o]) => u === "/api/materials/films/2" && o?.method === "PUT"
      )
    ).toHaveLength(1);
    expect(within(films).getByLabelText("Название:")).toHaveValue("");
  });

  it("should create springs and hide length field for bobbin kind", async () => {
    let springGets = 0;

    global.fetch = jest.fn((url, options) => {
      if (url === "/api/references") {
        return jsonResponse([]);
      }
      if (url === "/api/materials/springs" && options?.method === "POST") {
        const body = JSON.parse(options.body);
        if (body.kind === "BOBBIN") {
          return jsonResponse({ id: 1 });
        }
        return jsonResponse({ id: 2 });
      }
      if (url === "/api/materials/springs") {
        springGets += 1;
        if (springGets <= 1) {
          return jsonResponse([]);
        }
        return jsonResponse([
          {
            id: 1,
            name: "Бобина 1",
            kind: "BOBBIN",
            price: "100",
            length: null,
            diameter: 9,
          },
          {
            id: 2,
            name: "Полоска 1",
            kind: "STRIP",
            price: "40",
            length: 500,
            diameter: 9,
          },
        ]);
      }
      const catalog = catalogGets()(url);
      if (catalog) {
        return catalog;
      }
      return jsonResponse({}, 404);
    });

    renderPage(<ReferencesMaterials />);

    const springs = await screen.findByRole("region", { name: "Пружины" });

    expect(within(springs).queryByLabelText("Длина:")).not.toBeInTheDocument();

    await userEvent.type(within(springs).getByLabelText("Название:"), "Бобина 1");
    await userEvent.type(within(springs).getByLabelText("Цена:"), "100");
    await userEvent.type(within(springs).getByLabelText("Диаметр:"), "9");
    await userEvent.click(
      within(springs).getByRole("button", { name: "Сохранить" }),
    );

    await waitFor(() => {
      const postCall = global.fetch.mock.calls.find(
        ([u, o]) => u === "/api/materials/springs" && o?.method === "POST",
      );
      expect(postCall).toBeDefined();
      const body = JSON.parse(postCall[1].body);
      expect(body).toEqual({
        name: "Бобина 1",
        kind: "BOBBIN",
        price: "100",
        diameter: 9,
      });
      expect(body).not.toHaveProperty("length");
    });

    await userEvent.selectOptions(within(springs).getByLabelText("Вид:"), "STRIP");
    expect(within(springs).getByLabelText("Длина:")).toBeInTheDocument();

    await userEvent.type(within(springs).getByLabelText("Название:"), "Полоска 1");
    await userEvent.type(within(springs).getByLabelText("Цена:"), "40");
    await userEvent.type(within(springs).getByLabelText("Диаметр:"), "9");
    await userEvent.type(within(springs).getByLabelText("Длина:"), "500");
    await userEvent.click(
      within(springs).getByRole("button", { name: "Сохранить" }),
    );

    await waitFor(() => {
      const posts = global.fetch.mock.calls.filter(
        ([u, o]) => u === "/api/materials/springs" && o?.method === "POST",
      );
      const stripPost = posts[posts.length - 1];
      expect(JSON.parse(stripPost[1].body)).toEqual({
        name: "Полоска 1",
        kind: "STRIP",
        price: "40",
        diameter: 9,
        length: 500,
      });
    });

    await userEvent.selectOptions(within(springs).getByLabelText("Вид:"), "BOBBIN");
    expect(within(springs).queryByLabelText("Длина:")).not.toBeInTheDocument();

    await waitFor(() => {
      expect(within(springs).getByText("Бобина 1")).toBeInTheDocument();
      expect(within(springs).getByText("Полоска 1")).toBeInTheDocument();
    });
    const table = within(springs).getByRole("table");
    expect(within(table).getByRole("cell", { name: "Бабина" })).toBeInTheDocument();
    expect(within(table).getByRole("cell", { name: "Полоска" })).toBeInTheDocument();
  });

  it("should create a sheet with fractional thickness and show it in the table", async () => {
    let sheetGets = 0;

    global.fetch = jest.fn((url, options) => {
      if (url === "/api/references") {
        return jsonResponse([]);
      }
      if (url === "/api/materials/sheets" && options?.method === "POST") {
        return jsonResponse({ id: 1 });
      }
      if (url === "/api/materials/sheets") {
        sheetGets += 1;
        if (sheetGets <= 1) {
          return jsonResponse([]);
        }
        return jsonResponse([
          {
            id: 10,
            paper: {
              name: "Тонкая",
              density: 80,
              thickness: 0.15,
              price_per_kilo: "90",
            },
            format: { name: "SRA3", width: 320, height: 450 },
          },
        ]);
      }
      const catalog = catalogGets()(url);
      if (catalog) {
        return catalog;
      }
      return jsonResponse({}, 404);
    });

    renderPage(<ReferencesMaterials />);

    const sheets = await screen.findByRole("region", { name: "Листы" });
    const paperFieldset = within(sheets).getByRole("group", { name: "Бумага" });
    await userEvent.type(within(paperFieldset).getByLabelText("Название:"), "Тонкая");
    await userEvent.type(within(paperFieldset).getByLabelText("Плотность:"), "80");
    await userEvent.type(within(paperFieldset).getByLabelText("Толщина:"), "0.15");
    await userEvent.type(within(paperFieldset).getByLabelText("Цена за кг:"), "90");
    const formatFieldset = within(sheets).getByRole("group", {
      name: "Формат листа",
    });
    await userEvent.type(within(formatFieldset).getByLabelText("Название:"), "SRA3");
    await userEvent.type(within(formatFieldset).getByLabelText("Ширина:"), "320");
    await userEvent.type(within(formatFieldset).getByLabelText("Высота:"), "450");
    await userEvent.click(
      within(sheets).getByRole("button", { name: "Сохранить" }),
    );

    await waitFor(() => {
      const postCall = global.fetch.mock.calls.find(
        ([u, o]) => u === "/api/materials/sheets" && o?.method === "POST",
      );
      expect(JSON.parse(postCall[1].body).paper.thickness).toBe(0.15);
    });

    await waitFor(() => {
      expect(within(sheets).getByText("0.15")).toBeInTheDocument();
    });
  });

  it("should delete a cutter row and show load error only in that catalog", async () => {
    let cutterGets = 0;

    global.fetch = jest.fn((url, options) => {
      if (url === "/api/references") {
        return jsonResponse([]);
      }
      if (url === "/api/equipment/cutters/3" && options?.method === "DELETE") {
        return empty204Response();
      }
      if (url === "/api/equipment/cutters") {
        cutterGets += 1;
        if (cutterGets <= 1) {
          return jsonResponse([{ id: 3, name: "Резак 3", max_stack: 100 }]);
        }
        return jsonResponse([]);
      }
      if (url === "/api/equipment/printers") {
        return jsonResponse({ detail: "printers down" }, 500);
      }
      const catalog = catalogGets()(url);
      if (catalog) {
        return catalog;
      }
      return jsonResponse({}, 404);
    });

    renderPage(<ReferencesEquipment />);

    const cutters = await screen.findByRole("region", { name: "Резаки" });
    await waitFor(() => {
      expect(within(cutters).getByText("3")).toBeInTheDocument();
    });

    await userEvent.click(within(cutters).getByRole("button", { name: "Удалить" }));

    await waitFor(() => {
      expect(
        global.fetch.mock.calls.some(
          ([u, o]) => u === "/api/equipment/cutters/3" && o?.method === "DELETE"
        )
      ).toBe(true);
      expect(within(cutters).queryByText("3")).not.toBeInTheDocument();
    });

    const printers = screen.getByRole("region", { name: "Принтеры" });
    await waitFor(() => {
      expect(within(printers).getByRole("alert")).toHaveTextContent(
        "printers down"
      );
    });
    expect(screen.getByRole("region", { name: "Ламинаторы" })).toBeInTheDocument();
  });

  describe("base markups block", () => {
    it("should show Наценка heading and default 80s when nothing is saved", async () => {
      mockFetch((url) => {
        if (url === "/api/references") {
          return jsonResponse([]);
        }
        return jsonResponse({}, 404);
      });

      renderPage(<ReferenceValues />);

      const section = await waitFor(() => markupSection());
      await waitFor(() => {
        expect(within(section).getByLabelText("Общая:")).toHaveValue(80);
        expect(within(section).getByLabelText("Переплёт:")).toHaveValue(80);
        expect(within(section).getByLabelText("Работы:")).toHaveValue(80);
      });
    });

    it("should PUT valid integer markups", async () => {
      mockFetch((url, options) => {
        if (url === "/api/base-markups" && options?.method === "PUT") {
          return empty204Response();
        }
        if (url === "/api/references") {
          return jsonResponse([]);
        }
        return jsonResponse({}, 404);
      });

      renderPage(<ReferenceValues />);

      const section = await waitFor(() => markupSection());
      await waitFor(() => {
        expect(within(section).getByLabelText("Общая:")).toHaveValue(80);
      });

      await userEvent.clear(within(section).getByLabelText("Общая:"));
      await userEvent.type(within(section).getByLabelText("Общая:"), "10");
      await userEvent.clear(within(section).getByLabelText("Переплёт:"));
      await userEvent.type(within(section).getByLabelText("Переплёт:"), "20");
      await userEvent.clear(within(section).getByLabelText("Работы:"));
      await userEvent.type(within(section).getByLabelText("Работы:"), "30");
      await userEvent.click(
        within(section).getByRole("button", { name: "Сохранить" }),
      );

      await waitFor(() => {
        const putCall = global.fetch.mock.calls.find(
          ([u, o]) => u === "/api/base-markups" && o?.method === "PUT",
        );
        expect(putCall).toBeDefined();
        expect(JSON.parse(putCall[1].body)).toEqual({
          parts_markup: 10,
          binding_markup: 20,
          additional_work_markup: 30,
        });
      });
    });

    it("should reject empty markups without PUT", async () => {
      mockFetch((url) => {
        if (url === "/api/references") {
          return jsonResponse([]);
        }
        return jsonResponse({}, 404);
      });

      renderPage(<ReferenceValues />);

      const section = await waitFor(() => markupSection());
      await waitFor(() => {
        expect(within(section).getByLabelText("Общая:")).toHaveValue(80);
      });

      await userEvent.clear(within(section).getByLabelText("Общая:"));
      await userEvent.clear(within(section).getByLabelText("Переплёт:"));
      await userEvent.clear(within(section).getByLabelText("Работы:"));
      await userEvent.click(
        within(section).getByRole("button", { name: "Сохранить" }),
      );

      await waitFor(() => {
        expect(within(section).getByRole("alert")).toHaveTextContent(
          "Наценка должна быть целым числом",
        );
      });
      expect(
        global.fetch.mock.calls.some(
          ([u, o]) => u === "/api/base-markups" && o?.method === "PUT",
        ),
      ).toBe(false);
    });

    it("should show load error without filled default 80s", async () => {
      global.fetch = jest.fn((url, options) => {
        const catalog = catalogGets()(url);
        if (catalog) {
          return catalog;
        }
        if (url === "/api/base-markups" && (!options?.method || options.method === "GET")) {
          return jsonResponse({ detail: "markups unavailable" }, 500);
        }
        if (url === "/api/references") {
          return jsonResponse([]);
        }
        return jsonResponse({}, 404);
      });

      renderPage(<ReferenceValues />);

      const section = await waitFor(() => markupSection());
      await waitFor(() => {
        expect(within(section).getByRole("alert")).toHaveTextContent(
          "markups unavailable",
        );
      });
      expect(within(section).getByLabelText("Общая:")).toHaveValue(null);
      expect(within(section).getByLabelText("Переплёт:")).toHaveValue(null);
      expect(within(section).getByLabelText("Работы:")).toHaveValue(null);
    });

    it("should show save error and keep edited values on PUT failure", async () => {
      global.fetch = jest.fn((url, options) => {
        const catalog = catalogGets()(url);
        if (catalog) {
          return catalog;
        }
        if (url === "/api/base-markups" && options?.method === "PUT") {
          return jsonResponse({ detail: "save failed" }, 500);
        }
        const markups = baseMarkupsGet()(url, options);
        if (markups) {
          return markups;
        }
        if (url === "/api/references") {
          return jsonResponse([]);
        }
        return jsonResponse({}, 404);
      });

      renderPage(<ReferenceValues />);

      const section = await waitFor(() => markupSection());
      await waitFor(() => {
        expect(within(section).getByLabelText("Общая:")).toHaveValue(80);
      });

      await userEvent.clear(within(section).getByLabelText("Общая:"));
      await userEvent.type(within(section).getByLabelText("Общая:"), "11");
      await userEvent.clear(within(section).getByLabelText("Переплёт:"));
      await userEvent.type(within(section).getByLabelText("Переплёт:"), "22");
      await userEvent.clear(within(section).getByLabelText("Работы:"));
      await userEvent.type(within(section).getByLabelText("Работы:"), "33");
      await userEvent.click(
        within(section).getByRole("button", { name: "Сохранить" }),
      );

      await waitFor(() => {
        expect(within(section).getByRole("alert")).toHaveTextContent(
          "save failed",
        );
      });
      expect(within(section).getByLabelText("Общая:")).toHaveValue(11);
      expect(within(section).getByLabelText("Переплёт:")).toHaveValue(22);
      expect(within(section).getByLabelText("Работы:")).toHaveValue(33);
    });
  });
});
