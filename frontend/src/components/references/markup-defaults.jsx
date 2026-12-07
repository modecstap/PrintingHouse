import { useEffect, useId, useState } from "react";
import { NumberField } from "../generic/number-field/number-field";
import { useAbortableLoad } from "../../hooks/useAbortableLoad";
import { fetchBaseMarkups, saveBaseMarkups } from "../../lib/base-markups-api";
import { baseMarkupsToFormStrings } from "../../lib/base-markups";
import { isCoercibleIntegerField } from "../calculator/models/form-coerce";
import { coerceJsonInt } from "../../lib/coerce-json-int";
import SaveActions from "./save-actions";
import styles from "./references.module.css";

const EMPTY_FORM = {
  partsMarkup: "",
  bindingMarkup: "",
  additionalWorkMarkup: "",
};

const INTEGER_SAVE_ERROR = "Наценка должна быть целым числом";

export default function MarkupDefaults() {
  const headingId = useId();
  const {
    data,
    status: loadStatus,
    error: loadError,
  } = useAbortableLoad((signal) => fetchBaseMarkups(signal), []);

  const [form, setForm] = useState(EMPTY_FORM);
  const [saveState, setSaveState] = useState({ status: "idle" });

  useEffect(() => {
    if (loadStatus === "success" && data) {
      setForm(baseMarkupsToFormStrings(data));
    }
    if (loadStatus === "error") {
      setForm(EMPTY_FORM);
    }
  }, [loadStatus, data]);

  const handleSave = () => {
    const values = [
      form.partsMarkup,
      form.bindingMarkup,
      form.additionalWorkMarkup,
    ];
    if (!values.every(isCoercibleIntegerField)) {
      setSaveState({ status: "error", message: INTEGER_SAVE_ERROR });
      return;
    }
    setSaveState({ status: "loading" });
    saveBaseMarkups({
      parts_markup: coerceJsonInt(form.partsMarkup),
      binding_markup: coerceJsonInt(form.bindingMarkup),
      additional_work_markup: coerceJsonInt(form.additionalWorkMarkup),
    })
      .then(() => {
        setSaveState({ status: "idle" });
      })
      .catch((error) => {
        setSaveState({ status: "error", message: error.message });
      });
  };

  const saveError =
    saveState.status === "error" ? saveState.message : null;

  return (
    <section aria-labelledby={headingId} className={styles.catalogPanel}>
      <h3 id={headingId}>Наценка</h3>

      {loadStatus === "loading" && <div>Загрузка...</div>}

      {loadStatus === "error" && <div role="alert">{loadError}</div>}

      <div className={styles.formBlock}>
        <div className={styles.formRow}>
          <div className={styles.field}>
            <NumberField
              id="base-markups-parts"
              label="Общая"
              value={form.partsMarkup}
              onChange={(value) =>
                setForm((prev) => ({ ...prev, partsMarkup: value }))
              }
            />
          </div>
          <div className={styles.field}>
            <NumberField
              id="base-markups-binding"
              label="Переплёт"
              value={form.bindingMarkup}
              onChange={(value) =>
                setForm((prev) => ({ ...prev, bindingMarkup: value }))
              }
            />
          </div>
          <div className={styles.field}>
            <NumberField
              id="base-markups-works"
              label="Работы"
              value={form.additionalWorkMarkup}
              onChange={(value) =>
                setForm((prev) => ({ ...prev, additionalWorkMarkup: value }))
              }
            />
          </div>
        </div>
        <SaveActions
          loading={saveState.status === "loading"}
          onSave={handleSave}
          saveError={saveError}
        />
      </div>
    </section>
  );
}