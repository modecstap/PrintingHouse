import { Dropdown } from "../../generic/dropdown/dropdown";
import { NumberField } from "../../generic/number-field/number-field";
import { TextField } from "../../generic/text-field/text-field";
import styles from "../calculator.module.css";
import {
  applyBindingTypeChange,
  BINDING_TYPE_OPTIONS,
  bindingKindEquipmentFields,
  bindingKindPublicFields,
  getBindingKind,
} from "../models/binding-kinds";
import { catalogDropdownOptions } from "../models/catalog-options";

const BINDING_SIDE_OPTIONS = [
  { value: "SHORT", label: "Короткая" },
  { value: "LONG", label: "Длинная" },
];

function BindingCatalogField({ field, binding, catalogRows, onChange }) {
  return (
    <Dropdown
      id={field.dropdownId}
      label={field.uiLabel}
      value={binding[field.formKey] ?? ""}
      onChange={(next) => onChange({ ...binding, [field.formKey]: next })}
      emptyOptionLabel="—"
      options={catalogDropdownOptions(
        catalogRows,
        binding[field.formKey] ?? "",
        field.rowLabel,
        field.rowDetailLabel,
      )}
    />
  );
}

function BindingPublicField({ field, binding, onChange }) {
  if (field.uiType === "number") {
    return (
      <NumberField
        id={field.numberFieldId}
        label={field.uiLabel}
        value={binding[field.formKey] ?? ""}
        onChange={(next) => onChange({ ...binding, [field.formKey]: next })}
      />
    );
  }
  if (field.uiType === "money") {
    return (
      <TextField
        id={field.textFieldId}
        label={field.uiLabel}
        value={binding[field.formKey] ?? ""}
        inputMode="decimal"
        onChange={(next) => onChange({ ...binding, [field.formKey]: next })}
      />
    );
  }
  return null;
}

export default function BindingSection({
  binding,
  bindingMarkup = "80",
  profitHidden = false,
  catalogs,
  showEquipmentDetails = false,
  onBindingMarkupChange = () => {},
  onChange,
}) {
  const kind = getBindingKind(binding.type);

  return (
    <>
      <Dropdown
        id="calculator-binding"
        label="Переплёт"
        value={binding.type}
        onChange={(nextType) =>
          onChange(applyBindingTypeChange(binding, nextType, catalogs))
        }
        emptyOptionLabel="Нет"
        options={BINDING_TYPE_OPTIONS}
      />
      {binding.type ? (
        <>
          <Dropdown
            id="calculator-binding-side"
            label="Сторона"
            value={binding.side}
            onChange={(side) => onChange({ ...binding, side })}
            emptyOptionLabel="—"
            options={BINDING_SIDE_OPTIONS}
          />
          <div className={profitHidden ? styles.sensitiveBlur : undefined}>
            <TextField
              id="calculator-binding-markup"
              label="Наценка"
              type="number"
              value={bindingMarkup}
              onChange={onBindingMarkupChange}
            />
          </div>
          {kind
            ? bindingKindPublicFields(kind).map((field) => (
                <BindingPublicField
                  key={field.formKey}
                  field={field}
                  binding={binding}
                  onChange={onChange}
                />
              ))
            : null}
          {kind && showEquipmentDetails && !kind.hideEquipmentPanel
            ? bindingKindEquipmentFields(kind).map((field) => (
                <BindingCatalogField
                  key={field.formKey}
                  field={field}
                  binding={binding}
                  catalogRows={catalogs?.[field.catalogKey] ?? []}
                  onChange={onChange}
                />
              ))
            : null}
        </>
      ) : null}
    </>
  );
}