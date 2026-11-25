import { Dropdown } from "../../generic/dropdown/dropdown";
import { TextField } from "../../generic/text-field/text-field";
import { applyBindingTypeChange } from "../models/order";
import {
  catalogSelectOptionLabel,
  springLabel,
  springShortLabel,
} from "../models/catalog-label";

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

export default function BindingSection({ binding, springs, onChange }) {
  const springList = springs ?? [];
  const springValue = binding.springId ?? "";

  return (
    <>
      <Dropdown
        id="calculator-binding"
        label="Переплёт"
        value={binding.type}
        onChange={(nextType) =>
          onChange(applyBindingTypeChange(binding, nextType, springList))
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
          <TextField
            id="calculator-binding-salary"
            label="Зарплата"
            value={binding.salary}
            inputMode="decimal"
            onChange={(salary) => onChange({ ...binding, salary })}
          />
          {binding.type === "SPIRAL" ? (
            <Dropdown
              id="calculator-binding-spring"
              label="Пружина"
              value={springValue}
              onChange={(springId) => onChange({ ...binding, springId })}
              emptyOptionLabel="—"
              options={springList.map((spring) => ({
                value: String(spring.id),
                label: catalogSelectOptionLabel({
                  value: springValue,
                  optionValue: spring.id,
                  shortLabel: springShortLabel(spring),
                  detailLabel: springLabel(spring),
                }),
              }))}
            />
          ) : (
            <TextField
              id="calculator-binding-material-price"
              label="Цена материала"
              value={binding.materialPrice}
              inputMode="decimal"
              onChange={(materialPrice) =>
                onChange({ ...binding, materialPrice })
              }
            />
          )}
        </>
      ) : null}
    </>
  );
}