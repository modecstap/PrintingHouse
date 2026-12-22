import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import Auth from "./auth";
import { jsonResponse } from "../../test-utils/json-response";
import { renderWithToken } from "../../test-utils/render-with-token";

describe("Auth", () => {
  const originalFetch = global.fetch;

  beforeEach(() => {
    if (!global.structuredClone) {
      global.structuredClone = (value) => JSON.parse(JSON.stringify(value));
    }
    localStorage.clear();
  });

  afterEach(() => {
    global.fetch = originalFetch;
    localStorage.clear();
  });

  it("should store the access token when login succeeds", async () => {
    global.fetch = jest.fn((url, options) => {
      if (url === "/auth/token" && options?.method === "POST") {
        const body = JSON.parse(options.body);
        expect(body).toEqual({
          username: "alice",
          password: "secret",
        });
        return jsonResponse({ access_token: "jwt-abc" });
      }
      if (url === "/auth/me") {
        return jsonResponse({ role: "engineer" });
      }
      return jsonResponse({}, 404);
    });

    const { container } = renderWithToken(<Auth />, { token: null });
    expect(
      screen.getByRole("heading", { name: "Вход", level: 1 }),
    ).toBeInTheDocument();
    const [usernameInput, passwordInput] = container.querySelectorAll("input");

    await userEvent.type(usernameInput, "alice");
    await userEvent.type(passwordInput, "secret");
    await userEvent.click(screen.getByRole("button", { name: "Войти" }));

    await waitFor(() => {
      expect(localStorage.getItem("access_token")).toBe("jwt-abc");
    });
    expect(screen.getByText("Вход выполнен: токен сохранён")).toBeInTheDocument();
  });

  it("should remove the access token when the user logs out", async () => {
    global.fetch = jest.fn((url) => {
      if (url === "/auth/me") {
        return jsonResponse({ role: "engineer" });
      }
      return jsonResponse({}, 404);
    });

    renderWithToken(<Auth />, { token: "jwt-abc" });
    await userEvent.click(screen.getByRole("button", { name: "Выйти" }));

    expect(localStorage.getItem("access_token")).toBeNull();
    expect(screen.getByText("Выход выполнен")).toBeInTheDocument();
  });

  it("should show unknown role error and not store token when login returns 403", async () => {
    global.fetch = jest.fn((url, options) => {
      if (url === "/auth/token" && options?.method === "POST") {
        return jsonResponse(
          { detail: "Неизвестная роль пользователя" },
          403,
        );
      }
      return jsonResponse({}, 404);
    });

    const { container } = renderWithToken(<Auth />, { token: null });
    const [usernameInput, passwordInput] = container.querySelectorAll("input");

    await userEvent.type(usernameInput, "alice");
    await userEvent.type(passwordInput, "secret");
    await userEvent.click(screen.getByRole("button", { name: "Войти" }));

    await waitFor(() => {
      expect(
        screen.getByText("Неизвестная роль пользователя"),
      ).toBeInTheDocument();
    });
    expect(localStorage.getItem("access_token")).toBeNull();
  });

  it("should show unassigned role message when user role is unassigned", async () => {
    global.fetch = jest.fn((url) => {
      if (url === "/auth/me") {
        return jsonResponse({ role: "unassigned" });
      }
      return jsonResponse({}, 404);
    });

    renderWithToken(<Auth />, { token: "jwt-unassigned" });

    expect(
      await screen.findByText("Роль ещё не назначена. Обратитесь к администратору."),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Войти" })).toBeInTheDocument();
  });

  it("should not show unassigned role message for engineer", async () => {
    global.fetch = jest.fn((url) => {
      if (url === "/auth/me") {
        return jsonResponse({ role: "engineer" });
      }
      return jsonResponse({}, 404);
    });

    renderWithToken(<Auth />, { token: "jwt-engineer" });

    await waitFor(() => {
      expect(screen.getByRole("button", { name: "Выйти" })).toBeInTheDocument();
    });
    expect(
      screen.queryByText("Роль ещё не назначена. Обратитесь к администратору."),
    ).not.toBeInTheDocument();
  });

  it("should not show unassigned role message when not authenticated", () => {
    global.fetch = jest.fn(() => jsonResponse({}, 404));

    renderWithToken(<Auth />, { token: null });

    expect(
      screen.queryByText("Роль ещё не назначена. Обратитесь к администратору."),
    ).not.toBeInTheDocument();
  });
});
