import { useMemo, useState } from "react";
import { applyOperationCatalogDefaults } from "../models/apply-catalogs";
import {
  emptyDieCutOperation,
  emptyFilmFields,
  emptyLaminateOperation,
  emptyPaperFields,
  filmOptionFromCatalog,
  isLaminationActive,
  paperFromSheet,
  sheetFormatFromSheet,
} from "../models/form";
import {
  catalogSelectOptionLabel,
  chromaLabel,
  edgesLabel,
  filmLabel,
  formatDetailLabel,
  formatLabel,
  filmShortLabel,
  sheetLabel,
} from "../models/catalog-label";
import { DIE_CUT_OPTIONS, LAMINATION_OPTIONS } from "../models/operation-options";
import {
  filterSheetsByPaperFilters,
  paperFiltersAfterDensityChange,
  paperFiltersAfterTypeChange,
  pressSheetForTypeAndDensity,
  resolvePaperSheetId,
  uniquePaperDensityOptionsFromSheets,
  uniquePaperTypeOptionsForDensity,
} from "../models/sheet-paper-filters";
import OperationFields from "./operation-fields";
import { Dropdown } from "../../generic/dropdown/dropdown";
import Button from "../../generic/button/button";
import { TextField } from "../../generic/text-field/text-field";
import styles from "../calculator.module.css";

function resolveFilmId(filmId, film, films) {
  if (filmId) {
    return filmId;
  }
  const match = films.find(
    (row) =>
      row.name === film.name &&
      row.price === film.price &&
      String(row.density) === String(film.density),
  );
  return match ? String(match.id) : "";
}

function clearPressSheet(block) {
  return {
    ...block,
    paperSheetId: "",
    paper: emptyPaperFields(),
    sheetFormat: { name: "", width: "0", height: "0" },
  };
}

function applyPressSheetToBlock(block, sheet) {
  if (!sheet) {
    return clearPressSheet(block);
  }
  return {
    ...block,
    paperSheetId: String(sheet.id),
    paper: paperFromSheet(sheet),
    sheetFormat: sheetFormatFromSheet(sheet),
  };
}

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
    let nextLaminate = block.laminate;
    let filmId = block.filmId;
    let film = block.film;
    const nextBlock = { ...block, lamination };
    if (isLaminationActive(lamination)) {
      nextLaminate = applyOperationCatalogDefaults(
        "laminate",
        block.laminate,
        catalogs,
        nextBlock,
      );
      if (!filmId) {
        const firstFilm = catalogs.films?.[0];
        if (firstFilm) {
          filmId = String(firstFilm.id);
          film = filmOptionFromCatalog(firstFilm);
        }
      }
    } else {
      nextLaminate = emptyLaminateOperation();
      filmId = "";
      film = emptyFilmFields();
    }
    onChange({
      ...block,
      lamination,
      laminate: nextLaminate,
      filmId,
      film,
    });
  };

  const setDieCut = (dieCut) => {
    let nextDieCutOperation;
    if (dieCut) {
      nextDieCutOperation = applyOperationCatalogDefaults(
        "die_cut",
        block.dieCutOperation,
        catalogs,
        { ...block, dieCut: true },
      );
    } else {
      nextDieCutOperation = emptyDieCutOperation();
    }
    onChange({
      ...block,
      dieCut,
      dieCutOperation: nextDieCutOperation,
    });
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

  const selectTargetFormat = (formatId) => {
    if (formatId === "") {
      update({
        targetManual: true,
        targetFormatId: "",
        target: { ...block.target, name: "" },
      });
      return;
    }
    const row = formatRows.find((item) => item.id === formatId);
    if (!row) {
      return;
    }
    update({
      targetFormatId: formatId,
      targetManual: false,
      target: {
        name: row.name,
        width: String(row.width),
        height: String(row.height),
      },
    });
  };

  const selectChromaProfile = (chromaCatalogId) => {
    if (chromaCatalogId === "") {
      update({
        chromaManual: true,
        chromaCatalogId: "",
        chromaName: "",
      });
      return;
    }
    const row = chromaRows.find((item) => String(item.id) === chromaCatalogId);
    if (!row) {
      return;
    }
    update({
      chromaCatalogId,
      chromaName: row.name,
      chromaManual: false,
      cyan: String(row.cyan),
      magenta: String(row.magenta),
      yellow: String(row.yellow),
      black: String(row.black),
    });
  };

  const selectEdgesProfile = (edgesCatalogId) => {
    if (edgesCatalogId === "") {
      update({ edgesCatalogId: "", edgesName: "", edgesManual: true });
      return;
    }
    const row = edgesRows.find((item) => String(item.id) === edgesCatalogId);
    if (!row) {
      return;
    }
    update({
      edgesCatalogId,
      edgesName: row.name,
      edgesManual: false,
      bleeds: String(row.bleeds),
      spacing: String(row.spacing),
    });
  };

  const selectFilm = (filmId) => {
    const films = catalogs.films ?? [];
    if (filmId === "") {
      update({
        filmId: "",
        film: emptyFilmFields(),
      });
      return;
    }
    const film = films.find((row) => String(row.id) === filmId);
    if (!film) {
      update({ filmId });
      return;
    }
    update({
      filmId,
      film: filmOptionFromCatalog(film),
    });
  };

  const selectPaperSheet = (sheetId) => {
    if (sheetId === "") {
      onChange(clearPressSheet(block));
      return;
    }
    const sheet = sheets.find((row) => String(row.id) === sheetId);
    if (!sheet) {
      update({ paperSheetId: sheetId });
      return;
    }
    update({
      paperSheetId: sheetId,
      paper: paperFromSheet(sheet),
      sheetFormat: sheetFormatFromSheet(sheet),
    });
  };

  const paperSheetValue = resolvePaperSheetId(
    block.paperSheetId,
    block.paper,
    sheets,
  );

  const onPaperTypeChange = (nextType) => {
    const nextFilters = paperFiltersAfterTypeChange(
      sheets,
      block.paperDensity,
      block.paperSheetId,
      block.paper,
      nextType,
    );
    const next = {
      ...block,
      paperType: nextFilters.paperType,
      paperDensity: nextFilters.paperDensity,
    };
    onChange(
      applyPressSheetToBlock(
        next,
        pressSheetForTypeAndDensity(
          sheets,
          next.paperType,
          next.paperDensity,
          next.paperSheetId,
          next.paper,
        ),
      ),
    );
  };

  const onPaperDensityChange = (nextDensity) => {
    const nextFilters = paperFiltersAfterDensityChange(
      sheets,
      block.paperType,
      block.paperSheetId,
      block.paper,
      nextDensity,
    );
    const next = {
      ...block,
      paperDensity: nextFilters.paperDensity,
      paperType: nextFilters.paperType,
    };
    onChange(
      applyPressSheetToBlock(
        next,
        pressSheetForTypeAndDensity(
          sheets,
          next.paperType,
          next.paperDensity,
          next.paperSheetId,
          next.paper,
        ),
      ),
    );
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
              options={formatRows.map((row) => ({
                value: row.id,
                label: catalogSelectOptionLabel({
                  value: block.targetManual ? "" : block.targetFormatId,
                  optionValue: row.id,
                  shortLabel: formatLabel(row),
                  detailLabel: formatDetailLabel(row),
                }),
              }))}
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
              options={films.map((film) => ({
                value: String(film.id),
                label: catalogSelectOptionLabel({
                  value: filmValue,
                  optionValue: film.id,
                  shortLabel: filmShortLabel(film),
                  detailLabel: filmLabel(film),
                }),
              }))}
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