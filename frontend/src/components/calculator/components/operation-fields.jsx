import {
  catalogSelectOptionLabel,
  cutterDetailLabel,
  cutterLabel,
  laminatorDetailLabel,
  laminatorLabel,
  operatorDetailLabel,
  operatorLabel,
  printerDetailLabel,
  printerLabel,
} from "../models/catalog-label";
import { Dropdown } from "../../generic/dropdown/dropdown";
import styles from "../calculator.module.css";

const KIND_HEADING = {
  print: "Печать",
  laminate: "Ламинация",
  cut: "Рез",
  die_cut: "Высечка",
};

function catalogDropdownOptions(items, value, shortLabel, detailLabel) {
  return items.map((item) => ({
    value: String(item.id),
    label: catalogSelectOptionLabel({
      value,
      optionValue: item.id,
      shortLabel: shortLabel(item),
      detailLabel: detailLabel(item),
    }),
  }));
}

export default function OperationFields({ operation, catalogs, onChange }) {
  const heading = KIND_HEADING[operation.kind] ?? operation.kind;
  const idPrefix = `${operation.clientKey}`;

  if (operation.kind === "print") {
    return (
      <article
        className={styles.operationCard}
        role="region"
        aria-label={heading}
      >
        <div className={styles.fieldRow}>
          <Dropdown
            id={`${idPrefix}-printer`}
            label="Принтер"
            value={operation.printerId}
            onChange={(v) => onChange({ ...operation, printerId: v })}
            emptyOptionLabel="—"
            options={catalogDropdownOptions(
              catalogs.printers,
              operation.printerId,
              printerLabel,
              printerDetailLabel,
            )}
          />
          <Dropdown
            id={`${idPrefix}-press-operator`}
            label="печатник"
            value={operation.operatorId}
            onChange={(v) => onChange({ ...operation, operatorId: v })}
            emptyOptionLabel="—"
            options={catalogDropdownOptions(
              catalogs.pressOperators,
              operation.operatorId,
              operatorLabel,
              operatorDetailLabel,
            )}
          />
        </div>
      </article>
    );
  }

  if (operation.kind === "laminate") {
    return (
      <article
        className={styles.operationCard}
        aria-label={heading}
        role="region"
      >
        <div className={styles.fieldRow}>
          <Dropdown
            id={`${idPrefix}-laminator`}
            label="Ламинатор"
            value={operation.laminatorId}
            onChange={(v) => onChange({ ...operation, laminatorId: v })}
            emptyOptionLabel="—"
            options={catalogDropdownOptions(
              catalogs.laminators,
              operation.laminatorId,
              laminatorLabel,
              laminatorDetailLabel,
            )}
          />
          <Dropdown
            id={`${idPrefix}-laminate-operator`}
            label="Оператор"
            value={operation.operatorId}
            onChange={(v) => onChange({ ...operation, operatorId: v })}
            emptyOptionLabel="—"
            options={catalogDropdownOptions(
              catalogs.laminatorOperators,
              operation.operatorId,
              operatorLabel,
              operatorDetailLabel,
            )}
          />
        </div>
      </article>
    );
  }

  if (operation.kind === "cut") {
    return (
      <article
        className={styles.operationCard}
        aria-label={heading}
        role="region"
      >
        <div className={styles.fieldRow}>
          <Dropdown
            id={`${idPrefix}-cutter`}
            label="Резак"
            value={operation.cutterId}
            onChange={(v) => onChange({ ...operation, cutterId: v })}
            emptyOptionLabel="—"
            options={catalogDropdownOptions(
              catalogs.cutters,
              operation.cutterId,
              cutterLabel,
              cutterDetailLabel,
            )}
          />
          <Dropdown
            id={`${idPrefix}-cut-operator`}
            label="Рез"
            value={operation.operatorId}
            onChange={(v) => onChange({ ...operation, operatorId: v })}
            emptyOptionLabel="—"
            options={catalogDropdownOptions(
              catalogs.cutterOperators,
              operation.operatorId,
              operatorLabel,
              operatorDetailLabel,
            )}
          />
        </div>
      </article>
    );
  }

  if (operation.kind === "die_cut") {
    return (
      <article
        className={styles.operationCard}
        aria-label={heading}
        role="region"
      >
        <div className={styles.fieldRow}>
          <Dropdown
            id={`${idPrefix}-die-cut-operator`}
            label="Оператор"
            value={operation.operatorId}
            onChange={(v) => onChange({ ...operation, operatorId: v })}
            emptyOptionLabel="—"
            options={catalogDropdownOptions(
              catalogs.dieCutOperators ?? [],
              operation.operatorId,
              operatorLabel,
              operatorDetailLabel,
            )}
          />
        </div>
      </article>
    );
  }

  return null;
}
