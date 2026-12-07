import { catalogSelectOptionLabel } from "./catalog-label";

export function catalogDropdownOptions(items, value, shortLabel, detailLabel) {
  return (items ?? []).map((item) => {
    const short = shortLabel(item);
    const detail = detailLabel ? detailLabel(item) : short;
    return {
      value: String(item.id),
      label: catalogSelectOptionLabel({
        value,
        optionValue: item.id,
        shortLabel: short,
        detailLabel: detail,
      }),
      sortKey: short,
    };
  });
}