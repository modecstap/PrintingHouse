import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { emptyCatalogs, loadCatalogs } from "../lib/catalog-api";
import { errorText } from "../lib/error-text";

function toCatalogLoadState({ catalogs, error, errors }) {
  const merged = { ...emptyCatalogs(), ...catalogs };
  return {
    status: error ? "error" : "success",
    catalogs: merged,
    errors: errors ?? {},
    message: error,
  };
}

export function useCatalogs(enabled = true) {
  const [catalogLoadState, setCatalogLoadState] = useState({
    status: "loading",
    catalogs: emptyCatalogs(),
    errors: {},
    message: null,
  });
  const abortRef = useRef(null);

  const reloadCatalogs = useCallback(() => {
    if (!enabled) {
      return;
    }
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;
    setCatalogLoadState((prev) => ({
      ...prev,
      status: "loading",
    }));

    loadCatalogs(controller.signal)
      .then((result) => {
        if (controller.signal.aborted) {
          return;
        }
        setCatalogLoadState(toCatalogLoadState(result));
      })
      .catch((reason) => {
        if (controller.signal.aborted || reason?.name === "AbortError") {
          return;
        }
        const message = errorText(reason, String(reason));
        setCatalogLoadState({
          status: "error",
          catalogs: emptyCatalogs(),
          errors: {},
          message,
        });
      });
  }, [enabled]);

  useEffect(() => {
    if (!enabled) {
      return () => abortRef.current?.abort();
    }
    reloadCatalogs();
    return () => abortRef.current?.abort();
  }, [reloadCatalogs, enabled]);

  return { catalogLoadState, reloadCatalogs };
}

const CatalogContext = createContext(null);

export function CatalogProvider({ children, enabled = true }) {
  const { catalogLoadState, reloadCatalogs } = useCatalogs(enabled);
  const value = useMemo(
    () => ({ catalogLoadState, reloadCatalogs }),
    [catalogLoadState, reloadCatalogs],
  );
  return (
    <CatalogContext.Provider value={value}>{children}</CatalogContext.Provider>
  );
}

export function useCatalogLoad() {
  const value = useContext(CatalogContext);
  if (!value) {
    throw new Error("useCatalogLoad must be used within CatalogProvider");
  }
  return value;
}
