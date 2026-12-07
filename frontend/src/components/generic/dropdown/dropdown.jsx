import fieldStyles from "../field/field.module.css";
import styles from "./dropdown.module.css";

function compareDropdownOptions(a, b) {
  const left = a.sortKey ?? a.label;
  const right = b.sortKey ?? b.label;
  return String(left).localeCompare(String(right), "ru", {
    sensitivity: "base",
  });
}

export function Dropdown({
  id,
  label,
  value,
  onChange,
  options,
  disabled,
  emptyOptionLabel,
}) {
  return (
    <div className={fieldStyles.field}>
      <label className={fieldStyles.label} htmlFor={id}>{label}:</label>
      <select
        id={id}
        className={`${fieldStyles.control} ${fieldStyles.selectInput}${
          value === "" || value == null ? ` ${styles.unset}` : ""
        }`}
        value={value ?? ""}
        onChange={(e) => onChange(e.target.value)}
        disabled={disabled}
      >
        {emptyOptionLabel != null && (
          <option value="">{emptyOptionLabel}</option>
        )}
        {[...options].sort(compareDropdownOptions).map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </div>
  );
}