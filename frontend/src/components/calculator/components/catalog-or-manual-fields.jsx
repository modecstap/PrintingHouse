import { Dropdown } from "../../generic/dropdown/dropdown";

export default function CatalogOrManualFields({
  idPrefix,
  label,
  rows,
  manual,
  listId,
  onSelect,
  options,
  children,
}) {
  const showDropdown = rows.length > 0;
  const showManualFields = !showDropdown || manual;

  return (
    <>
      {showDropdown ? (
        <Dropdown
          id={idPrefix}
          label={label}
          value={manual ? "" : listId}
          onChange={onSelect}
          emptyOptionLabel="Вручную"
          options={options}
        />
      ) : null}
      {showManualFields ? children : null}
    </>
  );
}