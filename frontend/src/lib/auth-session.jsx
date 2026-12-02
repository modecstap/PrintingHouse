import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { fetchCurrentUserRole } from "../components/auth/api/current-user";
import { setUnauthorizedHandler } from "./api";

const TOKEN_KEY = "access_token";

const AuthSessionContext = createContext(null);

function readStoredToken() {
  return localStorage.getItem(TOKEN_KEY);
}

const IDLE_ROLE_STATE = { status: "idle" };

export function AuthSessionProvider({ children }) {
  const [token, setToken] = useState(() => readStoredToken());
  const [roleState, setRoleState] = useState(
    () => (readStoredToken() ? { status: "loading" } : IDLE_ROLE_STATE),
  );
  const roleAbortRef = useRef(null);

  const login = useCallback((accessToken) => {
    localStorage.setItem(TOKEN_KEY, accessToken);
    setToken(accessToken);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    setToken(null);
    setRoleState(IDLE_ROLE_STATE);
  }, []);

  const refreshRole = useCallback(
    async (signal, options = {}) => {
      const { silent = false } = options;
      if (!token) {
        setRoleState(IDLE_ROLE_STATE);
        return IDLE_ROLE_STATE;
      }
      if (!silent) {
        setRoleState({ status: "loading" });
      }
      try {
        const role = await fetchCurrentUserRole(signal);
        const next = { status: "success", role };
        setRoleState(next);
        return next;
      } catch (error) {
        if (error?.name === "AbortError") {
          throw error;
        }
        if (!localStorage.getItem(TOKEN_KEY)) {
          return IDLE_ROLE_STATE;
        }
        const message =
          error instanceof Error ? error.message : String(error);
        const next = { status: "error", message };
        setRoleState(next);
        return next;
      }
    },
    [token],
  );

  useEffect(() => {
    setUnauthorizedHandler(logout);
    return () => setUnauthorizedHandler(null);
  }, [logout]);

  useEffect(() => {
    if (!token) {
      setRoleState(IDLE_ROLE_STATE);
      return undefined;
    }

    roleAbortRef.current?.abort();
    const controller = new AbortController();
    roleAbortRef.current = controller;
    setRoleState({ status: "loading" });

    fetchCurrentUserRole(controller.signal)
      .then((role) => {
        if (controller.signal.aborted) {
          return;
        }
        setRoleState({ status: "success", role });
      })
      .catch((error) => {
        if (controller.signal.aborted || error?.name === "AbortError") {
          return;
        }
        if (!localStorage.getItem(TOKEN_KEY)) {
          return;
        }
        const message =
          error instanceof Error ? error.message : String(error);
        setRoleState({ status: "error", message });
      });

    return () => controller.abort();
  }, [token]);

  const roleStatus = roleState.status;
  const role = roleState.status === "success" ? roleState.role : undefined;
  const roleError =
    roleState.status === "error" ? roleState.message : undefined;

  const value = useMemo(
    () => ({
      isAuthenticated: Boolean(token),
      login,
      logout,
      roleStatus,
      role,
      roleError,
      refreshRole,
    }),
    [token, login, logout, roleStatus, role, roleError, refreshRole],
  );

  return (
    <AuthSessionContext.Provider value={value}>
      {children}
    </AuthSessionContext.Provider>
  );
}

export function useAuthSession() {
  const ctx = useContext(AuthSessionContext);
  if (!ctx) {
    throw new Error("useAuthSession must be used within AuthSessionProvider");
  }
  return ctx;
}