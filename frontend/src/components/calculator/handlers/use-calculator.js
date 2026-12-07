import { useEffect, useRef, useState } from "react";
import { useAuthSession } from "../../auth/auth-session";
import {
  baseMarkupsToFormStrings,
  FALLBACK_BASE_MARKUPS,
} from "../../../lib/base-markups";
import { fetchBaseMarkups } from "../../../lib/base-markups-api";
import { emptyCatalogs, loadCatalogs } from "../../../lib/catalog-api";
import { fetchOrderForm, quoteOrder, replaceOrder, saveOrder } from "../api/order";
import {
  applyCatalogsToForm,
  applyBlockCatalogDefaults,
} from "../models/apply-catalogs";
import {
  emptyAdditionalWork,
  emptyBlock,
  emptyCalculatorForm,
} from "../models/form";
import { isCalculatorFormReadyForQuote } from "../models/form-readiness";
import { errorText } from "../../../lib/error-text";

async function withFreshRole(refreshRole, form, signal) {
  let roleResult;
  try {
    roleResult = await refreshRole(signal, { silent: true });
  } catch (error) {
    if (error?.name === "AbortError") {
      throw error;
    }
    return { kind: "role-failed" };
  }
  if (roleResult.status !== "success") {
    return { kind: "role-failed" };
  }
  if (!isCalculatorFormReadyForQuote(form, roleResult.role)) {
    return { kind: "form-not-ready" };
  }
  return { kind: "ok", role: roleResult.role };
}

function catalogStateFromLoadState(catalogLoadState) {
  const merged = { ...emptyCatalogs(), ...catalogLoadState.catalogs };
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
  presetsState,
} = {}) {
  const catalogsFromApp = catalogLoadState !== undefined;
  const { isAuthenticated, roleStatus, role, refreshRole } = useAuthSession();

  const [markupDefaults, setMarkupDefaults] = useState(() =>
    baseMarkupsToFormStrings(FALLBACK_BASE_MARKUPS),
  );
  const markupDefaultsRef = useRef(markupDefaults);
  const presetAppliedRef = useRef(false);

  const [form, setForm] = useState(initialForm);
  const [report, setReport] = useState(initialReport);
  const [catalogState, setCatalogState] = useState(() =>
    catalogsFromApp
      ? catalogStateFromLoadState(catalogLoadState)
      : {
          status: "loading",
          catalogs: emptyCatalogs(),
          message: null,
        },
  );
  const [quoteState, setQuoteState] = useState({ status: "idle" });
  const [saveState, setSaveState] = useState({ status: "idle" });
  const [savedId, setSavedId] = useState(null);
  const [selectedPresetId, setSelectedPresetId] = useState("");
  const [presetLoadState, setPresetLoadState] = useState({ status: "idle" });
  const quoteRequestId = useRef(0);

  useEffect(() => {
    markupDefaultsRef.current = markupDefaults;
  }, [markupDefaults]);

  useEffect(() => {
    if (!isAuthenticated) {
      return undefined;
    }
    const controller = new AbortController();
    const snapshotBeforeFetch = markupDefaultsRef.current;

    fetchBaseMarkups(controller.signal)
      .then((dto) => {
        if (controller.signal.aborted) {
          return;
        }
        const nextDefaults = baseMarkupsToFormStrings(dto);
        setMarkupDefaults(nextDefaults);
        setForm((prev) => {
          if (editingOrderId != null) {
            return prev;
          }
          if (presetAppliedRef.current) {
            return prev;
          }
          if (
            prev.partsMarkup !== snapshotBeforeFetch.partsMarkup ||
            prev.bindingMarkup !== snapshotBeforeFetch.bindingMarkup
          ) {
            return prev;
          }
          return {
            ...prev,
            partsMarkup: nextDefaults.partsMarkup,
            bindingMarkup: nextDefaults.bindingMarkup,
          };
        });
      })
      .catch(() => {});

    return () => controller.abort();
  }, [isAuthenticated, editingOrderId]);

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
      const merged = { ...emptyCatalogs(), ...catalogs };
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
            : presetsState.status === "error"
              ? presetsState.message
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
        let fresh;
        try {
          fresh = await withFreshRole(refreshRole, form, controller.signal);
        } catch (error) {
          if (error?.name === "AbortError") {
            return;
          }
          return;
        }
        if (requestId !== quoteRequestId.current) {
          return;
        }
        if (fresh.kind === "role-failed") {
          quoteRequestId.current += 1;
          setReport(null);
          setQuoteState({ status: "idle" });
          return;
        }
        if (fresh.kind === "form-not-ready") {
          return;
        }

        setQuoteState({ status: "loading" });
        setSaveState((prev) =>
          prev.status === "error" ? { status: "idle" } : prev,
        );
        quoteOrder(form, controller.signal, catalogState.catalogs.sheets)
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
              message: errorText(error, "Произошла неизвестная ошибка"),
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
      const fresh = await withFreshRole(refreshRole, form, undefined);
      if (fresh.kind !== "ok") {
        setSaveState({ status: "idle" });
        return;
      }
      const id =
        editingOrderId != null
          ? await replaceOrder(
              editingOrderId,
              form,
              catalogState.catalogs.sheets,
            )
          : await saveOrder(form, catalogState.catalogs.sheets);
      setSavedId(id);
      setSaveState({ status: "success" });
      if (onSaved) {
        onSaved(id);
      }
    } catch (error) {
      setSaveState({
        status: "error",
        message: errorText(error, "Произошла неизвестная ошибка"),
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

  const changeBinding = (binding) => {
    setForm({
      ...form,
      binding,
      ...(!binding.type
        ? { bindingMarkup: markupDefaults.bindingMarkup }
        : {}),
    });
  };

  const changeBindingMarkup = (bindingMarkup) => {
    setForm({ ...form, bindingMarkup });
  };

  const changeCount = (count) => {
    setForm({ ...form, count });
  };

  const changeDescription = (description) => {
    setForm({ ...form, description });
  };

  const changePartsMarkup = (partsMarkup) => {
    setForm({ ...form, partsMarkup });
  };

  const addAdditionalWork = () => {
    setForm({
      ...form,
      additionalWorks: [
        ...form.additionalWorks,
        emptyAdditionalWork(markupDefaults.additionalWorkMarkup),
      ],
    });
  };

  const changeAdditionalWorks = (additionalWorks) => {
    setForm({ ...form, additionalWorks });
  };

  const selectPreset = async (orderId) => {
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
      presetAppliedRef.current = true;
      setForm(applyCatalogsToForm(loaded, catalogState.catalogs));
      setPresetLoadState({ status: "success" });
    } catch (error) {
      setPresetLoadState({
        status: "error",
        message: errorText(error, "Не удалось загрузить пресет"),
      });
    }
  };

  return {
    form,
    report,
    catalogState,
    quoteState,
    savedId,
    selectedPresetId,
    actionBusy,
    actionError,
    presetBusy,
    handleSave,
    updateBlock,
    removeBlock,
    addBlock,
    selectPreset,
    changeBinding,
    changeBindingMarkup,
    changeCount,
    changeDescription,
    changePartsMarkup,
    addAdditionalWork,
    changeAdditionalWorks,
  };
}