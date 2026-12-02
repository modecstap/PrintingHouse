import { Dropdown } from "../../generic/dropdown/dropdown";
import styles from "../calculator.module.css";
import { catalogDropdownOptions } from "../models/catalog-options";
import { getOperationKind } from "../models/operation-kinds";

export default function OperationFields({
  kind,
  idPrefix,
  operation,
  catalogs,
  onChange,
}) {
  const opKind = getOperationKind(kind);
  if (!opKind) {
    return null;
  }

  return (
    <article
      className={styles.operationCard}
      role="region"
      aria-label={opKind.heading}
    >
      <div className={styles.fieldRow}>
        {opKind.fields.map((field) => (
          <Dropdown
            key={field.formKey}
            id={`${idPrefix}-${field.dropdownSuffix}`}
            label={field.uiLabel}
            value={operation[field.formKey]}
            onChange={(v) => onChange({ ...operation, [field.formKey]: v })}
            emptyOptionLabel="—"
            options={catalogDropdownOptions(
              catalogs[field.catalogKey] ?? [],
              operation[field.formKey],
              field.rowLabel,
              field.rowDetailLabel,
            )}
          />
        ))}
      </div>
    </article>
  );
}