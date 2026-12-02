import { useEffect, useRef, useState } from "react";
import { useAuthSession } from "../../../lib/auth-session";
import { fetchReferences } from "../../references/api/references";
import { fetchOrderForm } from "../../orders/api/orders";
import { loadCatalogs } from "../api/catalog";
import { quoteOrder, replaceOrder, saveOrder } from "../api/order";
import {
  applyCatalogsToForm,
  applyBlockCatalogDefaults,
} from "../models/apply-catalogs";
import { emptyBlock, emptyCalculatorForm } from "../models/form";
import { isCalculatorFormReadyForQuote } from "../models/form-readiness";

const EMPTY_CATALOGS = {
  printers: [],
  laminators: [],
  cutters: [],
  stapleBinders: [],
  glueBinders: [],
  spiralBinders: [],
  pressOperators: [],
  laminatorOperators: [],
  cutterOperators: [],
  dieCutOperators: [],
  stapleOperators: [],
  glueOperators: [],
  spiralOperators: [],
  sheets: [],
  films: [],
  staples: [],
  glues: [],
  springs: [],
  edges: [],
  chroma: [],
  formats: [],
};

function catalogStateFromLoadState(catalogLoadState) {
  const merged = { ...EMPTY_CATALOGS, ...catalogLoadState.catalogs };
  return {
    status: catalogLoadState.status,
    catalogs: merged,
    message: catalogLoadState.message ?? null,
  };
}

export function useCalculator({
  initialForm = emptyCalculatorForm(),
  initialReport = null,
  editingOrderId = null,
  onSaved,
  catalogLoadState,
} = {}) {
  const catalogsFromApp = catalogLoadState !== undefined;
  const { roleStatus, role, refreshRole } = useAuthSession();

  const [form, setForm] = useState(initialForm);
  const [report, setReport] = useState(initialReport);
  const [catalogState, setCatalogState] = useState(() =>
    catalogsFromApp
      ? catalogStateFromLoadState(catalogLoadState)
      : {
          status: "loading",
          catalogs: EMPTY_CATALOGS,
          message: null,
        },
  );
  const [quoteState, setQuoteState] = useState({ status: "idle" });
  const [saveState, setSaveState] = useState({ status: "idle" });
  const [savedId, setSavedId] = useState(null);
  const [referencesState, setReferencesState] = useState({
    status: "loading",
    references: [],
    message: null,
  });
  const [selectedPresetId, setSelectedPresetId] = useState("");
  const [presetLoadState, setPresetLoadState] = useState({ status: "idle" });
  const quoteRequestId = useRef(0);

  useEffect(() => {
    if (!catalogsFromApp) {
      return undefined;
    }
    const next = catalogStateFromLoadState(catalogLoadState);
    setCatalogState(next);
    if (next.status === "success") {
      setForm((prev) => applyCatalogsToForm(prev, next.catalogs));
    }
  }, [catalogsFromApp, catalogLoadState]);

  useEffect(() => {
    if (catalogsFromApp) {
      return undefined;
    }
    const controller = new AbortController();
    loadCatalogs(controller.signal).then(({ catalogs, error }) => {
      if (controller.signal.aborted) {
        return;
      }
      const merged = { ...EMPTY_CATALOGS, ...catalogs };
      setCatalogState({
        status: error ? "error" : "success",
        catalogs: merged,
        message: error,
      });
      if (!error) {
        setForm((prev) => applyCatalogsToForm(prev, merged));
      }
    });
    return () => controller.abort();
  }, [catalogsFromApp]);

  useEffect(() => {
    const controller = new AbortController();
    fetchReferences(controller.signal)
      .then((references) => {
        if (controller.signal.aborted) {
          return;
        }
        setReferencesState({ status: "success", references, message: null });
      })
      .catch((error) => {
        if (error?.name === "AbortError" || controller.signal.aborted) {
          return;
        }
        setReferencesState({
          status: "error",
          references: [],
          message:
            error instanceof Error
              ? error.message
              : "Не удалось загрузить пресеты",
        });
      });
    return () => controller.abort();
  }, []);

  const actionBusy =
    quoteState.status === "loading" || saveState.status === "loading";

  const actionError =
    quoteState.status === "error"
      ? quoteState.message
      : saveState.status === "error"
        ? saveState.message
        : presetLoadState.status === "error"
          ? presetLoadState.message
          : catalogState.status === "error"
            ? catalogState.message
            : referencesState.status === "error"
              ? referencesState.message
              : null;

  const presetBusy = presetLoadState.status === "loading";

  useEffect(() => {
    if (
      roleStatus !== "success" ||
      catalogState.status !== "success" ||
      presetBusy ||
      !isCalculatorFormReadyForQuote(form, role)
    ) {
      return undefined;
    }

    const requestId = ++quoteRequestId.current;
    const controller = new AbortController();
    const timer = setTimeout(() => {
      void (async () => {
        let roleResult;
        try {
          roleResult = await refreshRole(controller.signal, { silent: true });
        } catch (error) {
          if (error?.name === "AbortError") {
            return;
          }
          return;
        }
        if (requestId !== quoteRequestId.current) {
          return;
        }
        if (roleResult.status !== "success") {
          quoteRequestId.current += 1;
          setReport(null);
          setQuoteState({ status: "idle" });
          return;
        }
        if (!isCalculatorFormReadyForQuote(form, roleResult.role)) {
          return;
        }

        setQuoteState({ status: "loading" });
        setSaveState((prev) =>
          prev.status === "error" ? { status: "idle" } : prev,
        );
        quoteOrder(form, controller.signal)
          .then((nextReport) => {
            if (requestId !== quoteRequestId.current) {
              return;
            }
            setReport(nextReport);
            setQuoteState({ status: "success" });
          })
          .catch((error) => {
            if (error?.name === "AbortError") {
              return;
            }
            if (requestId !== quoteRequestId.current) {
              return;
            }
            setReport(null);
            setQuoteState({
              status: "error",
              message:
                error instanceof Error
                  ? error.message
                  : "Произошла неизвестная ошибка",
            });
          });
      })();
    }, 300);

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [
    form,
    role,
    roleStatus,
    catalogState.status,
    presetBusy,
    refreshRole,
  ]);

  const handleSave = async () => {
    if (roleStatus !== "success" || !isCalculatorFormReadyForQuote(form, role)) {
      return;
    }
    setSaveState({ status: "loading" });
    setQuoteState((prev) =>
      prev.status === "error" ? { status: "idle" } : prev,
    );
    setSavedId(null);
    try {
      const roleResult = await refreshRole(undefined, { silent: true });
      if (roleResult.status !== "success") {
        setSaveState({ status: "idle" });
        return;
      }
      if (!isCalculatorFormReadyForQuote(form, roleResult.role)) {
        setSaveState({ status: "idle" });
        return;
      }
      const id =
        editingOrderId != null
          ? await replaceOrder(editingOrderId, form)
          : await saveOrder(form);
      setSavedId(id);
      setSaveState({ status: "success" });
      if (onSaved) {
        onSaved(id);
      }
    } catch (error) {
      setSaveState({
        status: "error",
        message:
          error instanceof Error ? error.message : "Произошла неизвестная ошибка",
      });
    }
  };

  const updateBlock = (clientKey, nextBlock) => {
    setForm({
      ...form,
      blocks: form.blocks.map((block) =>
        block.clientKey === clientKey ? nextBlock : block,
      ),
    });
  };

  const removeBlock = (clientKey) => {
    setForm({
      ...form,
      blocks: form.blocks.filter((block) => block.clientKey !== clientKey),
    });
  };

  const addBlock = () => {
    setForm({
      ...form,
      blocks: [
        ...form.blocks,
        applyBlockCatalogDefaults(emptyBlock(), catalogState.catalogs),
      ],
    });
  };

  const handlePresetChange = async (event) => {
    const orderId = event.target.value;
    setSelectedPresetId(orderId);
    setPresetLoadState({ status: "idle" });
    setQuoteState((prev) =>
      prev.status === "error" ? { status: "idle" } : prev,
    );
    setSaveState((prev) =>
      prev.status === "error" ? { status: "idle" } : prev,
    );
    if (orderId === "") {
      return;
    }

    setPresetLoadState({ status: "loading" });
    setReport(null);
    setSavedId(null);
    try {
      const loaded = await fetchOrderForm(Number(orderId));
      setForm(applyCatalogsToForm(loaded, catalogState.catalogs));
      setPresetLoadState({ status: "success" });
    } catch (error) {
      setPresetLoadState({
        status: "error",
        message:
          error instanceof Error ? error.message : "Не удалось загрузить пресет",
      });
    }
  };

  return {
    form,
    setForm,
    report,
    catalogState,
    quoteState,
    savedId,
    referencesState,
    selectedPresetId,
    actionBusy,
    actionError,
    presetBusy,
    handleSave,
    updateBlock,
    removeBlock,
    addBlock,
    handlePresetChange,
  };
}