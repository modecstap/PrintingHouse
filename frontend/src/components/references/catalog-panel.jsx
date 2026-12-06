import { useId, useState } from "react";
import {
  createCatalog,
  deleteCatalog,
  replaceCatalog,
} from "./api/catalog";
import Button from "../generic/button/button";
import SaveActions from "./save-actions";
import { NumberField } from "../generic/number-field/number-field";
import Table from "../generic/table/table";
import { Dropdown } from "../generic/dropdown/dropdown";
import { TextField } from "../generic/text-field/text-field";
import { useCatalogLoad } from "../../hooks/useCatalogs";
import styles from "./references.module.css";

function isFieldGroup(fieldDef) {
  return Array.isArray(fieldDef.fields);
}

function selectOptionsFromCatalog(field, catalogs) {
  const spec = field.optionsFrom;
  if (!spec) {
    return field.options ?? [];
  }
  const rows = catalogs[spec.catalog] ?? [];
  return rows.map((row) => ({
    value: row[spec.value],
    label: row[spec.label],
  }));
}

export default function CatalogPanel({ def, rows, listStatus, listError }) {
  const headingId = useId();
  const { catalogLoadState, reloadCatalogs } = useCatalogLoad();
  const [form, setForm] = useState(def.emptyForm);
  const [saveState, setSaveState] = useState({ status: "idle" });
  const [deleteError, setDeleteError] = useState(null);
  const [editingId, setEditingId] = useState(null);
  const [deletingId, setDeletingId] = useState(null);

  const handleFieldChange = (name, value) => {
    setForm((prev) => {
      const next = { ...prev, [name]: value };
      if (name === "kind" && value === "BOBBIN") {
        next.length = "";
      }
      if (name === "kind" && value === "ROLL") {
        next.format_name = "";
        next.format_width = "";
        next.format_height = "";
      }
      return next;
    });
  };

  const isFieldVisible = (field) => {
    if (!field.visibleWhen) {
      return true;
    }
    const { field: watchField, equals } = field.visibleWhen;
    return form[watchField] === equals;
  };

  const renderField = (field) => {
    const inputId = `${def.key}-${field.name}`;
    const common = {
      id: inputId,
      label: field.label,
      value: form[field.name] ?? "",
      onChange: (value) => handleFieldChange(field.name, value),
    };
    if (field.inputType === "select") {
      return (
        <Dropdown
          id={inputId}
          label={field.label}
          value={form[field.name] ?? ""}
          onChange={(value) => handleFieldChange(field.name, value)}
          options={selectOptionsFromCatalog(field, catalogLoadState.catalogs)}
          emptyOptionLabel={field.emptyOptionLabel}
        />
      );
    }
    if (field.inputType === "number") {
      return (
        <NumberField
          {...common}
          step={field.step}
          min={field.min}
          max={field.max}
        />
      );
    }
    if (field.inputMode === "decimal") {
      return <TextField {...common} inputMode="decimal" />;
    }
    return <TextField {...common} />;
  };

  const handleSave = () => {
    setSaveState({ status: "loading" });
    setDeleteError(null);
    const payload = def.toPayload(form);
    const body =
      editingId != null && def.putBodyIncludesId
        ? { id: editingId, ...payload }
        : payload;
    const request =
      editingId != null
        ? replaceCatalog(def.itemPath(editingId), body)
        : createCatalog(def.listPath, body);

    request
      .then(() => {
        setForm(def.emptyForm);
        setEditingId(null);
        setSaveState({ status: "idle" });
        reloadCatalogs();
      })
      .catch((error) => {
        setSaveState({ status: "error", message: error.message });
      });
  };

  const handleCancel = () => {
    setForm(def.emptyForm);
    setEditingId(null);
    setSaveState({ status: "idle" });
  };

  const handleEdit = (row) => {
    setForm(def.formFromRow(row));
    setEditingId(row.id);
    setSaveState({ status: "idle" });
    setDeleteError(null);
  };

  const handleDelete = (row) => {
    setDeleteError(null);
    setDeletingId(row.id);
    (def.deleteWithBody
      ? deleteCatalog(def.listPath, def.toDeleteBody(row))
      : deleteCatalog(def.itemPath(row.id)))
      .then(() => {
        reloadCatalogs();
        if (editingId === row.id) {
          setForm(def.emptyForm);
          setEditingId(null);
        }
      })
      .catch((error) => {
        setDeleteError(error.message);
      })
      .finally(() => {
        setDeletingId(null);
      });
  };

  const saveError = saveState.status === "error" ? saveState.message : null;

  return (
    <section aria-labelledby={headingId} className={styles.catalogPanel}>
      <h3 id={headingId}>{def.title}</h3>

      {listStatus === "loading" && <div>Загрузка...</div>}

      {listStatus === "error" && <div role="alert">{listError}</div>}

      {listStatus === "success" && (
        <Table>
          <thead>
            <tr>
              {def.columns.map((col, index) => (
                <th key={`${col.header}-${index}`} scope="col">
                  {col.header}
                </th>
              ))}
              <th scope="col" className={styles.actionsCol} />
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id}>
                {def.columns.map((col, index) => (
                  <td key={`${col.header}-${index}`}>{col.render(row)}</td>
                ))}
                <td className={styles.actionsCol}>
                  {def.canReplace && (
                    <Button type="button" onClick={() => handleEdit(row)}>
                      Изменить
                    </Button>
                  )}
                  <Button
                    type="button"
                    disabled={deletingId === row.id}
                    onClick={() => handleDelete(row)}
                  >
                    Удалить
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </Table>
      )}

      <div className={styles.formBlock}>
        <div className={styles.formRow}>
          {def.fields.map((fieldDef) => {
            if (isFieldGroup(fieldDef)) {
              if (
                fieldDef.visibleWhen &&
                form[fieldDef.visibleWhen.field] !== fieldDef.visibleWhen.equals
              ) {
                return null;
              }
              return (
                <fieldset key={fieldDef.legend} className={styles.fieldset}>
                  <legend>{fieldDef.legend}</legend>
                  <div className={styles.formRow}>
                    {fieldDef.fields.filter(isFieldVisible).map((field) => (
                      <div key={field.name} className={styles.field}>
                        {renderField(field)}
                      </div>
                    ))}
                  </div>
                </fieldset>
              );
            }
            if (!isFieldVisible(fieldDef)) {
              return null;
            }
            return (
              <div key={fieldDef.name} className={styles.field}>
                {renderField(fieldDef)}
              </div>
            );
          })}
        </div>
        <SaveActions
          loading={saveState.status === "loading"}
          onSave={handleSave}
          saveError={saveError}
        >
          {editingId != null && (
            <Button type="button" onClick={handleCancel}>
              Отмена
            </Button>
          )}
        </SaveActions>
        {deleteError && <div role="alert">{deleteError}</div>}
      </div>
    </section>
  );
}
