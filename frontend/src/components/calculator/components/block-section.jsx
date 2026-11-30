import { useMemo, useState } from "react";
import {
  blockAfterChromaSelect,
  blockAfterDieCutChange,
  blockAfterEdgesSelect,
  blockAfterFilmSelect,
  blockAfterLaminationChange,
  blockAfterPaperDensityChange,
  blockAfterPaperSheetSelect,
  blockAfterPaperTypeChange,
  blockAfterTargetFormatSelect,
  resolveFilmId,
} from "../models/block-updates";
import { isLaminationActive } from "../models/form";
import {
  chromaLabel,
  edgesLabel,
  filmLabel,
  formatDetailLabel,
  formatLabel,
  filmShortLabel,
  sheetLabel,
} from "../models/catalog-label";
import { catalogDropdownOptions } from "../models/catalog-options";
import { DIE_CUT_OPTIONS, LAMINATION_OPTIONS } from "../models/operation-options";
import {
  filterSheetsByPaperFilters,
  resolvePaperSheetId,
  uniquePaperDensityOptionsFromSheets,
  uniquePaperTypeOptionsForDensity,
} from "../models/sheet-paper-filters";
import OperationFields from "./operation-fields";
import { Dropdown } from "../../generic/dropdown/dropdown";
import Button from "../../generic/button/button";
import { TextField } from "../../generic/text-field/text-field";
import styles from "../calculator.module.css";

export default function BlockSection({
  block,
  index,
  catalogs,
  soleBlock,
  onChange,
  onRemove,
}) {
  const idPrefix = block.clientKey;
  const sheets = catalogs.sheets ?? [];

  const [equipmentOpen, setEquipmentOpen] = useState(false);

  const laminationActive = isLaminationActive(block.lamination);

  const paperDensityOptions = useMemo(
    () => uniquePaperDensityOptionsFromSheets(sheets),
    [sheets],
  );
  const paperTypeOptions = useMemo(
    () => uniquePaperTypeOptionsForDensity(sheets, block.paperDensity),
    [sheets, block.paperDensity],
  );
  const filteredSheets = useMemo(
    () =>
      filterSheetsByPaperFilters(sheets, block.paperType, block.paperDensity),
    [sheets, block.paperType, block.paperDensity],
  );

  const update = (partial) => onChange({ ...block, ...partial });

  const setLamination = (lamination) => {
    onChange(blockAfterLaminationChange(block, lamination, catalogs));
  };

  const setDieCut = (dieCut) => {
    onChange(blockAfterDieCutChange(block, dieCut, catalogs));
  };

  const formatRows = catalogs.formats ?? [];
  const showFormatDropdown = formatRows.length > 0;
  const showManualTargetFields = !showFormatDropdown || block.targetManual;

  const edgesRows = catalogs.edges ?? [];
  const showEdgesDropdown = edgesRows.length > 0;
  const showManualEdgeFields = !showEdgesDropdown || block.edgesManual;

  const chromaRows = catalogs.chroma ?? [];
  const showChromaDropdown = chromaRows.length > 0;
  const showManualChromaFields = !showChromaDropdown || block.chromaManual;

  const applyBlockUpdate = (next) => {
    if (next !== null) {
      onChange(next);
    }
  };

  const selectTargetFormat = (formatId) => {
    applyBlockUpdate(blockAfterTargetFormatSelect(block, formatId, formatRows));
  };

  const selectChromaProfile = (chromaCatalogId) => {
    applyBlockUpdate(
      blockAfterChromaSelect(block, chromaCatalogId, chromaRows),
    );
  };

  const selectEdgesProfile = (edgesCatalogId) => {
    applyBlockUpdate(blockAfterEdgesSelect(block, edgesCatalogId, edgesRows));
  };

  const selectFilm = (filmId) => {
    const films = catalogs.films ?? [];
    onChange(blockAfterFilmSelect(block, filmId, films));
  };

  const selectPaperSheet = (sheetId) => {
    onChange(blockAfterPaperSheetSelect(block, sheetId, sheets));
  };

  const paperSheetValue = resolvePaperSheetId(
    block.paperSheetId,
    block.paper,
    sheets,
  );

  const onPaperTypeChange = (nextType) => {
    onChange(blockAfterPaperTypeChange(block, nextType, sheets));
  };

  const onPaperDensityChange = (nextDensity) => {
    onChange(blockAfterPaperDensityChange(block, nextDensity, sheets));
  };

  const films = catalogs.films ?? [];
  const filmValue = resolveFilmId(block.filmId, block.film, films);

  const pressSheetDisabled = !block.paperType || !block.paperDensity;

  return (
    <section className={styles.calculatorBlock}>
      <div className={styles.heading}>
        <h3 className={styles.blockHeading}>{`Часть ${index + 1}`}</h3>
        <TextField
          id={`${idPrefix}-block-count`}
          label="Листов"
          value={block.count}
          type="number"
          onChange={(v) => update({ count: v })}
        />
        <Button type="button" onClick={onRemove} disabled={soleBlock}>
          Удалить
        </Button>
      </div>

      <div className={styles.blockContent}>
        <div className={styles.left}>
          {showFormatDropdown && (
            <Dropdown
              id={`${idPrefix}-target-format`}
              label="Формат"
              value={block.targetManual ? "" : block.targetFormatId}
              onChange={selectTargetFormat}
              emptyOptionLabel="Вручную"
              options={catalogDropdownOptions(
                formatRows,
                block.targetManual ? "" : block.targetFormatId,
                formatLabel,
                formatDetailLabel,
              )}
            />
          )}
          {showManualTargetFields && (
            <>
              <TextField
                id={`${idPrefix}-target-width`}
                label="Ширина"
                value={block.target.width}
                type="number"
                onChange={(v) =>
                  update({ target: { ...block.target, width: v } })
                }
              />
              <TextField
                id={`${idPrefix}-target-height`}
                label="Высота"
                value={block.target.height}
                type="number"
                onChange={(v) =>
                  update({ target: { ...block.target, height: v } })
                }
              />
            </>
          )}
          {showEdgesDropdown && (
            <Dropdown
              id={`${idPrefix}-edges-profile`}
              label="Края"
              value={block.edgesManual ? "" : block.edgesCatalogId}
              onChange={selectEdgesProfile}
              emptyOptionLabel="Вручную"
              options={edgesRows.map((row) => ({
                value: String(row.id),
                label: edgesLabel(row),
              }))}
            />
          )}
          {showManualEdgeFields && (
            <>
              <TextField
                id={`${idPrefix}-bleeds`}
                label="Вылеты"
                value={block.bleeds}
                type="number"
                onChange={(v) => update({ bleeds: v })}
              />
              <TextField
                id={`${idPrefix}-spacing`}
                label="Поля"
                value={block.spacing}
                type="number"
                onChange={(v) => update({ spacing: v })}
              />
            </>
          )}
        </div>
        <div className={styles.right}>
          <Dropdown
            id={`${idPrefix}-paper-density-filter`}
            label="Плотность"
            value={block.paperDensity}
            onChange={onPaperDensityChange}
            emptyOptionLabel="—"
            options={paperDensityOptions}
          />
          <Dropdown
            id={`${idPrefix}-paper-type-filter`}
            label="Тип"
            value={block.paperType}
            onChange={onPaperTypeChange}
            emptyOptionLabel="—"
            options={paperTypeOptions}
            disabled={!block.paperDensity}
          />
          {laminationActive && (
            <Dropdown
              id={`${idPrefix}-film`}
              label="Плёнка"
              value={filmValue}
              onChange={selectFilm}
              emptyOptionLabel="—"
              options={catalogDropdownOptions(
                films,
                filmValue,
                filmShortLabel,
                filmLabel,
              )}
            />
          )}
        </div>
        <div className={styles.thirdColumn}>
          {showChromaDropdown && (
            <Dropdown
              id={`${idPrefix}-chroma`}
              label="Цветность"
              value={block.chromaManual ? "" : block.chromaCatalogId}
              onChange={selectChromaProfile}
              emptyOptionLabel="Вручную"
              options={chromaRows.map((row) => ({
                value: String(row.id),
                label: chromaLabel(row),
              }))}
            />
          )}
          {showManualChromaFields && (
            <>
              <TextField
                id={`${idPrefix}-chroma-cyan`}
                label="C"
                value={block.cyan}
                type="number"
                onChange={(v) => update({ cyan: v })}
              />
              <TextField
                id={`${idPrefix}-chroma-magenta`}
                label="M"
                value={block.magenta}
                type="number"
                onChange={(v) => update({ magenta: v })}
              />
              <TextField
                id={`${idPrefix}-chroma-yellow`}
                label="Y"
                value={block.yellow}
                type="number"
                onChange={(v) => update({ yellow: v })}
              />
              <TextField
                id={`${idPrefix}-chroma-black`}
                label="K"
                value={block.black}
                type="number"
                onChange={(v) => update({ black: v })}
              />
            </>
          )}
          <Dropdown
            id={`${idPrefix}-lamination`}
            label="Ламинация"
            value={block.lamination}
            onChange={setLamination}
            options={LAMINATION_OPTIONS}
          />
          <Dropdown
            id={`${idPrefix}-die-cut`}
            label="Высечка"
            value={block.dieCut ? "true" : "false"}
            onChange={(v) => setDieCut(v === "true")}
            options={DIE_CUT_OPTIONS}
          />
        </div>
      </div>

      <div className={styles.equipment}>
        <button
          type="button"
          className={styles.equipmentToggle}
          aria-expanded={equipmentOpen}
          aria-controls={`${idPrefix}-equipment`}
          aria-label="Оборудование"
          onClick={() => setEquipmentOpen((open) => !open)}
        >
          <span className={styles.equipmentToggleLine} />
          <span
            className={
              equipmentOpen ? styles.equipmentChevronOpen : styles.equipmentChevron
            }
            aria-hidden="true"
          />
        </button>
        {equipmentOpen && (
          <div id={`${idPrefix}-equipment`} className={styles.operations}>
            <Dropdown
              id={`${idPrefix}-paper-sheet`}
              label="Печатный лист"
              value={paperSheetValue}
              onChange={selectPaperSheet}
              emptyOptionLabel="—"
              options={filteredSheets.map((sheet) => ({
                value: String(sheet.id),
                label: sheetLabel(sheet),
              }))}
              disabled={pressSheetDisabled}
            />
            <OperationFields
              kind="print"
              idPrefix={`${idPrefix}-print`}
              operation={block.print}
              catalogs={catalogs}
              onChange={(next) => update({ print: next })}
            />
            {laminationActive && (
              <OperationFields
                kind="laminate"
                idPrefix={`${idPrefix}-laminate`}
                operation={block.laminate}
                catalogs={catalogs}
                onChange={(next) => update({ laminate: next })}
              />
            )}
            <OperationFields
              kind="cut"
              idPrefix={`${idPrefix}-cut`}
              operation={block.cut}
              catalogs={catalogs}
              onChange={(next) => update({ cut: next })}
            />
            {block.dieCut && (
              <OperationFields
                kind="die_cut"
                idPrefix={`${idPrefix}-die-cut`}
                operation={block.dieCutOperation}
                catalogs={catalogs}
                onChange={(next) => update({ dieCutOperation: next })}
              />
            )}
          </div>
        )}
      </div>
    </section>
  );
}