import { Dropdown } from "../../generic/dropdown/dropdown";
import ExpandToggle from "../../generic/expand-toggle/expand-toggle";
import { NumberField } from "../../generic/number-field/number-field";
import { TextField } from "../../generic/text-field/text-field";
import styles from "../calculator.module.css";
import { applyBindingTypeChange } from "../models/form";
import { springLabel, springShortLabel } from "../models/catalog-label";
import { catalogDropdownOptions } from "../models/catalog-options";

const BINDING_TYPE_OPTIONS = [
  { value: "STAPLE", label: "Скоба" },
  { value: "GLUE", label: "Клей" },
  { value: "SPIRAL", label: "Пружина" },
  { value: "HARDCOVER", label: "Твёрдый" },
];

const BINDING_SIDE_OPTIONS = [
  { value: "SHORT", label: "Короткая" },
  { value: "LONG", label: "Длинная" },
];

const namedRowLabel = (row) => row.name;

export default function BindingSection({
  binding,
  bindingMarkup = "80",
  profitHidden = false,
  catalogs,
  onBindingMarkupChange = () => {},
  onChange,
}) {
  const staples = catalogs?.staples ?? [];
  const glues = catalogs?.glues ?? [];
  const springs = catalogs?.springs ?? [];
  const stapleBinders = catalogs?.stapleBinders ?? [];
  const glueBinders = catalogs?.glueBinders ?? [];
  const spiralBinders = catalogs?.spiralBinders ?? [];
  const stapleOperators = catalogs?.stapleOperators ?? [];
  const glueOperators = catalogs?.glueOperators ?? [];
  const spiralOperators = catalogs?.spiralOperators ?? [];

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
          {binding.type === "STAPLE" ? (
            <NumberField
              id="calculator-binding-staple-count"
              label="Скоб"
              value={binding.stapleCount ?? ""}
              onChange={(stapleCount) => onChange({ ...binding, stapleCount })}
            />
          ) : null}
          {binding.type === "HARDCOVER" ? (
            <TextField
              id="calculator-binding-salary"
              label="Зарплата"
              value={binding.salary}
              inputMode="decimal"
              onChange={(salary) => onChange({ ...binding, salary })}
            />
          ) : null}
          {binding.type !== "HARDCOVER" ? (
            <ExpandToggle
              id="calculator-binding-equipment"
              aria-label="Подробности"
            >
              {binding.type === "STAPLE" ? (
                <>
                  <Dropdown
                    id="calculator-binding-staple"
                    label="Скоба"
                    value={binding.stapleId ?? ""}
                    onChange={(stapleId) => onChange({ ...binding, stapleId })}
                    emptyOptionLabel="—"
                    options={catalogDropdownOptions(
                      staples,
                      binding.stapleId,
                      namedRowLabel,
                      namedRowLabel,
                    )}
                  />
                  <Dropdown
                    id="calculator-binding-staple-binder"
                    label="Станок"
                    value={binding.stapleBinderId ?? ""}
                    onChange={(stapleBinderId) =>
                      onChange({ ...binding, stapleBinderId })
                    }
                    emptyOptionLabel="—"
                    options={catalogDropdownOptions(
                      stapleBinders,
                      binding.stapleBinderId,
                      namedRowLabel,
                      namedRowLabel,
                    )}
                  />
                  <Dropdown
                    id="calculator-binding-staple-operator"
                    label="Оператор"
                    value={binding.stapleOperatorId ?? ""}
                    onChange={(stapleOperatorId) =>
                      onChange({ ...binding, stapleOperatorId })
                    }
                    emptyOptionLabel="—"
                    options={catalogDropdownOptions(
                      stapleOperators,
                      binding.stapleOperatorId,
                      namedRowLabel,
                      namedRowLabel,
                    )}
                  />
                </>
              ) : null}
              {binding.type === "GLUE" ? (
                <>
                  <Dropdown
                    id="calculator-binding-glue"
                    label="Клей"
                    value={binding.glueId ?? ""}
                    onChange={(glueId) => onChange({ ...binding, glueId })}
                    emptyOptionLabel="—"
                    options={catalogDropdownOptions(
                      glues,
                      binding.glueId,
                      namedRowLabel,
                      namedRowLabel,
                    )}
                  />
                  <Dropdown
                    id="calculator-binding-glue-binder"
                    label="Станок"
                    value={binding.glueBinderId ?? ""}
                    onChange={(glueBinderId) =>
                      onChange({ ...binding, glueBinderId })
                    }
                    emptyOptionLabel="—"
                    options={catalogDropdownOptions(
                      glueBinders,
                      binding.glueBinderId,
                      namedRowLabel,
                      namedRowLabel,
                    )}
                  />
                  <Dropdown
                    id="calculator-binding-glue-operator"
                    label="Оператор"
                    value={binding.glueOperatorId ?? ""}
                    onChange={(glueOperatorId) =>
                      onChange({ ...binding, glueOperatorId })
                    }
                    emptyOptionLabel="—"
                    options={catalogDropdownOptions(
                      glueOperators,
                      binding.glueOperatorId,
                      namedRowLabel,
                      namedRowLabel,
                    )}
                  />
                </>
              ) : null}
              {binding.type === "SPIRAL" ? (
                <>
                  <Dropdown
                    id="calculator-binding-spring"
                    label="Пружина"
                    value={binding.springId ?? ""}
                    onChange={(springId) => onChange({ ...binding, springId })}
                    emptyOptionLabel="—"
                    options={catalogDropdownOptions(
                      springs,
                      binding.springId ?? "",
                      springShortLabel,
                      springLabel,
                    )}
                  />
                  <Dropdown
                    id="calculator-binding-spiral-binder"
                    label="Станок"
                    value={binding.spiralBinderId ?? ""}
                    onChange={(spiralBinderId) =>
                      onChange({ ...binding, spiralBinderId })
                    }
                    emptyOptionLabel="—"
                    options={catalogDropdownOptions(
                      spiralBinders,
                      binding.spiralBinderId,
                      namedRowLabel,
                      namedRowLabel,
                    )}
                  />
                  <Dropdown
                    id="calculator-binding-spiral-operator"
                    label="Оператор"
                    value={binding.spiralOperatorId ?? ""}
                    onChange={(spiralOperatorId) =>
                      onChange({ ...binding, spiralOperatorId })
                    }
                    emptyOptionLabel="—"
                    options={catalogDropdownOptions(
                      spiralOperators,
                      binding.spiralOperatorId,
                      namedRowLabel,
                      namedRowLabel,
                    )}
                  />
                </>
              ) : null}
            </ExpandToggle>
          ) : null}
        </>
      ) : null}
    </>
  );
}