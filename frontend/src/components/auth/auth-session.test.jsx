import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { AuthSessionProvider, useAuthSession } from "./auth-session";
import { requestJson, setUnauthorizedHandler } from "../../lib/api";
import { jsonResponse } from "../../test-utils/json-response";

function SessionProbe() {
  const { isAuthenticated, login, logout, roleStatus, role, roleError } =
    useAuthSession();
  return (
    <div>
      <span data-testid="authenticated">
        {isAuthenticated ? "yes" : "no"}
      </span>
      <span data-testid="role-status">{roleStatus}</span>
      <span data-testid="role">{role ?? ""}</span>
      <span data-testid="role-error">{roleError ?? ""}</span>
      <button type="button" onClick={() => login("jwt-new")}>
        Login
      </button>
      <button type="button" onClick={logout}>
        Logout
      </button>
    </div>
  );
}

describe("AuthSessionProvider", () => {
  const originalFetch = global.fetch;

  beforeEach(() => {
    localStorage.clear();
  });

  afterEach(() => {
    global.fetch = originalFetch;
    setUnauthorizedHandler(null);
    localStorage.clear();
  });

  it("should reflect stored token on mount", async () => {
    localStorage.setItem("access_token", "jwt-stored");
    global.fetch = jest.fn((url) => {
      if (url === "/auth/me") {
        return jsonResponse({ role: "engineer" });
      }
      return jsonResponse({}, 404);
    });

    render(
      <AuthSessionProvider>
        <SessionProbe />
      </AuthSessionProvider>,
    );

    expect(screen.getByTestId("authenticated")).toHaveTextContent("yes");

    await waitFor(() => {
      expect(screen.getByTestId("role-status")).toHaveTextContent("success");
    });
    expect(screen.getByTestId("role")).toHaveTextContent("engineer");
  });

  it("should update session on login and logout", async () => {
    global.fetch = jest.fn((url) => {
      if (url === "/auth/me") {
        return jsonResponse({ role: "engineer" });
      }
      return jsonResponse({}, 404);
    });

    render(
      <AuthSessionProvider>
        <SessionProbe />
      </AuthSessionProvider>,
    );

    expect(screen.getByTestId("authenticated")).toHaveTextContent("no");
    expect(screen.getByTestId("role-status")).toHaveTextContent("idle");

    await userEvent.click(screen.getByRole("button", { name: "Login" }));

    expect(localStorage.getItem("access_token")).toBe("jwt-new");
    expect(screen.getByTestId("authenticated")).toHaveTextContent("yes");

    await waitFor(() => {
      expect(screen.getByTestId("role-status")).toHaveTextContent("success");
    });

    await userEvent.click(screen.getByRole("button", { name: "Logout" }));

    expect(localStorage.getItem("access_token")).toBeNull();
    expect(screen.getByTestId("authenticated")).toHaveTextContent("no");
    expect(screen.getByTestId("role-status")).toHaveTextContent("idle");
  });

  it("should reset session when requestJson receives 401", async () => {
    localStorage.setItem("access_token", "stale");
    global.fetch = jest.fn((url) => {
      if (url === "/auth/me") {
        return jsonResponse({ role: "engineer" });
      }
      return jsonResponse({}, 404);
    });

    render(
      <AuthSessionProvider>
        <SessionProbe />
      </AuthSessionProvider>,
    );

    await waitFor(() => {
      expect(screen.getByTestId("role-status")).toHaveTextContent("success");
    });

    global.fetch = jest.fn(async () => ({
      ok: false,
      status: 401,
      json: async () => ({ detail: "Unauthorized" }),
    }));

    await act(async () => {
      await expect(requestJson("/api/orders")).rejects.toThrow("Unauthorized");
    });

    await waitFor(() => {
      expect(screen.getByTestId("authenticated")).toHaveTextContent("no");
    });
    expect(localStorage.getItem("access_token")).toBeNull();
    expect(screen.getByTestId("role-status")).toHaveTextContent("idle");
  });

  it("should stay authenticated when session role fetch returns 403", async () => {
    localStorage.setItem("access_token", "jwt-stored");
    global.fetch = jest.fn((url) => {
      if (url === "/auth/me") {
        return jsonResponse(
          { detail: "Неизвестная роль пользователя" },
          403,
        );
      }
      return jsonResponse({}, 404);
    });

    render(
      <AuthSessionProvider>
        <SessionProbe />
      </AuthSessionProvider>,
    );

    await waitFor(() => {
      expect(screen.getByTestId("role-status")).toHaveTextContent("error");
    });

    expect(screen.getByTestId("authenticated")).toHaveTextContent("yes");
    expect(localStorage.getItem("access_token")).toBe("jwt-stored");
    expect(screen.getByTestId("role-error")).toHaveTextContent(
      "Неизвестная роль пользователя",
    );
  });

  it("should reset session when GET /auth/me returns 401", async () => {
    localStorage.setItem("access_token", "stale");

    global.fetch = jest.fn((url) => {
      if (url === "/auth/me") {
        return jsonResponse({ detail: "Could not validate credentials" }, 401);
      }
      return jsonResponse({}, 404);
    });

    render(
      <AuthSessionProvider>
        <SessionProbe />
      </AuthSessionProvider>,
    );

    await waitFor(() => {
      expect(screen.getByTestId("authenticated")).toHaveTextContent("no");
    });
    expect(localStorage.getItem("access_token")).toBeNull();
    expect(screen.getByTestId("role-status")).toHaveTextContent("idle");
  });
});