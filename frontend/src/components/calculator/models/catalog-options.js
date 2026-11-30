import { catalogSelectOptionLabel } from "./catalog-label";

export function catalogDropdownOptions(items, value, shortLabel, detailLabel) {
  return (items ?? []).map((item) => ({
    value: String(item.id),
    label: catalogSelectOptionLabel({
      value,
      optionValue: item.id,
      shortLabel: shortLabel(item),
      detailLabel: detailLabel(item),
    }),
  }));
}