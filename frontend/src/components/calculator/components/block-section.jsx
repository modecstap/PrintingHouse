import { useMemo } from "react";
import {
  blockAfterChromaSelect,
  blockAfterDieCutChange,
  blockAfterEdgesSelect,
  blockAfterFilmCoatingChange,
  blockAfterFilmDensityChange,
  blockAfterFilmKindChange,
  blockAfterFilmSelect,
  blockAfterLaminationChange,
  blockAfterLaminateOperationChange,
  blockAfterPaperDensityChange,
  blockAfterPaperSheetSelect,
  blockAfterPaperTypeChange,
  blockAfterTargetFormatSelect,
  blockAfterTargetSizeChange,
} from "../models/block-updates";
import {
  filmCoatingOptionsForBlock,
  filmDensityOptionsForBlock,
  filmKindOptionsForBlock,
  filmsForBlock,
  laminatorsForFilm,
} from "../models/lamination-compatibility";
import { isLaminationActive } from "../models/form";
import {
  chromaListId,
  edgesListId,
  targetListId,
} from "../models/catalog-or-manual";
import {
  chromaLabel,
  edgesLabel,
  filmLabel,
  formatDetailLabel,
  formatLabel,
  filmShortLabel,
  sheetLabel,
} from "../models/catalog-label";
import CatalogOrManualFields from "./catalog-or-manual-fields";
import { catalogDropdownOptions } from "../models/catalog-options";
import { DIE_CUT_OPTIONS, LAMINATION_OPTIONS } from "../models/operation-options";
import {
  filterSheetsByPaperFilters,
  sheetId,
  uniquePaperDensityOptionsFromSheets,
  uniquePaperTypeOptionsForDensity,
} from "../models/sheet-paper-filters";
import OperationFields from "./operation-fields";
import { Dropdown } from "../../generic/dropdown/dropdown";
import Button from "../../generic/button/button";
import { NumberField } from "../../generic/number-field/number-field";
import styles from "../calculator.module.css";

export default function BlockSection({
  block,
  index,
  catalogs,
  soleBlock,
  showEquipmentDetails = false,
  onChange,
  onRemove,
}) {
  const idPrefix = block.clientKey;
  const sheets = catalogs.sheets ?? [];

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
  const edgesRows = catalogs.edges ?? [];
  const chromaRows = catalogs.chroma ?? [];

  const applyBlockUpdate = (next) => {
    if (next !== null) {
      onChange(next);
    }
  };

  const selectTargetFormat = (formatId) => {
    applyBlockUpdate(
      blockAfterTargetFormatSelect(block, formatId, formatRows, catalogs),
    );
  };

  const selectChromaProfile = (chromaCatalogId) => {
    applyBlockUpdate(
      blockAfterChromaSelect(block, chromaCatalogId, chromaRows),
    );
  };

  const selectEdgesProfile = (edgesCatalogId) => {
    applyBlockUpdate(blockAfterEdgesSelect(block, edgesCatalogId, edgesRows));
  };

  const selectFilmKind = (filmKind) => {
    onChange(blockAfterFilmKindChange(block, filmKind, catalogs));
  };

  const selectFilmCoating = (filmCoating) => {
    onChange(blockAfterFilmCoatingChange(block, filmCoating, catalogs));
  };

  const selectFilmDensity = (filmDensity) => {
    onChange(blockAfterFilmDensityChange(block, filmDensity, catalogs));
  };

  const selectFilm = (filmId) => {
    onChange(blockAfterFilmSelect(block, filmId, catalogs));
  };

  const selectPaperSheet = (sheetId) => {
    onChange(blockAfterPaperSheetSelect(block, sheetId, sheets));
  };

  const paperSheetValue = sheetId(block.pressSheet, sheets);

  const onPaperTypeChange = (nextType) => {
    onChange(blockAfterPaperTypeChange(block, nextType, sheets));
  };

  const onPaperDensityChange = (nextDensity) => {
    onChange(blockAfterPaperDensityChange(block, nextDensity, sheets));
  };

  const films = catalogs.films ?? [];
  const laminators = catalogs.laminators ?? [];
  const filmKindOptions = useMemo(
    () => filmKindOptionsForBlock(films, block),
    [films, block],
  );
  const filmCoatingOptions = useMemo(
    () => filmCoatingOptionsForBlock(films, block),
    [films, block],
  );
  const filmDensityOptions = useMemo(
    () => filmDensityOptionsForBlock(films, block),
    [films, block],
  );
  const compatibleFilms = useMemo(
    () => filmsForBlock(films, block),
    [films, block],
  );
  const selectedFilm = useMemo(
    () => films.find((row) => String(row.id) === String(block.filmId)) ?? null,
    [films, block.filmId],
  );
  const laminateCatalogs = useMemo(
    () => ({
      ...catalogs,
      laminators: laminatorsForFilm(
        laminators,
        selectedFilm,
        block.lamination,
      ),
    }),
    [catalogs, laminators, selectedFilm, block.lamination],
  );
  const filmValue = block.filmId;

  const pressSheetDisabled = !block.paperType || !block.paperDensity;

  const filmDropdown = laminationActive ? (
    <Dropdown
      id={`${idPrefix}-film`}
      label="Плёнка"
      value={filmValue}
      onChange={selectFilm}
      emptyOptionLabel="—"
      disabled={
        !block.filmKind || !block.filmCoating || !block.filmDensity
      }
      options={catalogDropdownOptions(
        compatibleFilms,
        filmValue,
        filmShortLabel,
        filmLabel,
      )}
    />
  ) : null;

  return (
    <section className={styles.calculatorBlock}>
      <div className={styles.heading}>
        <h3 className={styles.blockHeading}>{`Часть ${index + 1}`}</h3>
        <Button type="button" onClick={onRemove} disabled={soleBlock}>
          Удалить
        </Button>
      </div>

      <div className={styles.blockContent}>
        <div className={styles.left}>
          <NumberField
            id={`${idPrefix}-block-count`}
            label="Листов"
            value={block.count}
            onChange={(v) => update({ count: v })}
          />
          <CatalogOrManualFields
            idPrefix={`${idPrefix}-target-format`}
            label="Формат"
            rows={formatRows}
            manual={block.targetManual}
            listId={targetListId(block)}
            onSelect={selectTargetFormat}
            options={catalogDropdownOptions(
              formatRows,
              targetListId(block),
              formatLabel,
              formatDetailLabel,
            )}
          >
            <NumberField
              id={`${idPrefix}-target-width`}
              label="Ширина"
              value={block.target.width}
              onChange={(v) =>
                onChange(
                  blockAfterTargetSizeChange(
                    block,
                    { width: v },
                    catalogs,
                  ),
                )
              }
            />
            <NumberField
              id={`${idPrefix}-target-height`}
              label="Высота"
              value={block.target.height}
              onChange={(v) =>
                onChange(
                  blockAfterTargetSizeChange(
                    block,
                    { height: v },
                    catalogs,
                  ),
                )
              }
            />
          </CatalogOrManualFields>
          <CatalogOrManualFields
            idPrefix={`${idPrefix}-edges-profile`}
            label="Края"
            rows={edgesRows}
            manual={block.edgesManual}
            listId={edgesListId(block)}
            onSelect={selectEdgesProfile}
            options={edgesRows.map((row) => ({
              value: String(row.id),
              label: edgesLabel(row),
            }))}
          >
            <NumberField
              id={`${idPrefix}-bleeds`}
              label="Вылеты"
              value={block.bleeds}
              onChange={(v) => update({ bleeds: v })}
            />
            <NumberField
              id={`${idPrefix}-spacing`}
              label="Поля"
              value={block.spacing}
              onChange={(v) => update({ spacing: v })}
            />
          </CatalogOrManualFields>
        </div>
        <div className={styles.right}>
          <h4 className={styles.columnGroupHeading}>Бумага</h4>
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
            <div className={styles.filmFiltersGroup}>
              <h4 className={styles.columnGroupHeading}>Плёнка</h4>
              <Dropdown
                id={`${idPrefix}-film-kind`}
                label="Тип"
                value={block.filmKind}
                onChange={selectFilmKind}
                emptyOptionLabel="—"
                options={filmKindOptions}
              />
              <Dropdown
                id={`${idPrefix}-film-coating`}
                label="Покрытие"
                value={block.filmCoating}
                onChange={selectFilmCoating}
                emptyOptionLabel="—"
                disabled={!block.filmKind}
                options={filmCoatingOptions}
              />
              <Dropdown
                id={`${idPrefix}-film-density`}
                label="Плотность"
                value={block.filmDensity}
                onChange={selectFilmDensity}
                emptyOptionLabel="—"
                disabled={!block.filmKind || !block.filmCoating}
                options={filmDensityOptions}
              />
            </div>
          )}
        </div>
        <div className={styles.thirdColumn}>
          <CatalogOrManualFields
            idPrefix={`${idPrefix}-chroma`}
            label="Цветность"
            rows={chromaRows}
            manual={block.chromaManual}
            listId={chromaListId(block)}
            onSelect={selectChromaProfile}
            options={chromaRows.map((row) => ({
              value: String(row.id),
              label: chromaLabel(row),
            }))}
          >
            <NumberField
              id={`${idPrefix}-chroma-cyan`}
              label="C"
              value={block.cyan}
              onChange={(v) => update({ cyan: v })}
            />
            <NumberField
              id={`${idPrefix}-chroma-magenta`}
              label="M"
              value={block.magenta}
              onChange={(v) => update({ magenta: v })}
            />
            <NumberField
              id={`${idPrefix}-chroma-yellow`}
              label="Y"
              value={block.yellow}
              onChange={(v) => update({ yellow: v })}
            />
            <NumberField
              id={`${idPrefix}-chroma-black`}
              label="K"
              value={block.black}
              onChange={(v) => update({ black: v })}
            />
          </CatalogOrManualFields>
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

      {showEquipmentDetails || laminationActive ? (
        <>
          {showEquipmentDetails ? (
            <Dropdown
              id={`${idPrefix}-paper-sheet`}
              label="Лист"
              value={paperSheetValue}
              onChange={selectPaperSheet}
              emptyOptionLabel="—"
              options={filteredSheets.map((sheet) => ({
                value: String(sheet.id),
                label: sheetLabel(sheet),
              }))}
              disabled={pressSheetDisabled}
            />
          ) : null}
          {filmDropdown}
          {showEquipmentDetails ? (
            <>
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
                  catalogs={laminateCatalogs}
                  onChange={(next) =>
                    onChange(
                      blockAfterLaminateOperationChange(block, next, catalogs),
                    )
                  }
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
            </>
          ) : null}
        </>
      ) : null}
    </section>
  );
}