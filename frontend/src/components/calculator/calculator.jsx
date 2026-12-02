import { useState } from "react";
import { emptyCalculatorForm } from "./models/form";
import {
  calculatorFormMissingFieldLabels,
  showsEquipmentDetails,
} from "./models/form-readiness";
import AdditionalWorkSection from "./components/additional-work-section";
import BindingSection from "./components/binding-section";
import BlockSection from "./components/block-section";
import MissingFieldsView from "./components/missing-fields-view";
import ReportView from "./components/report-view";
import Button from "../generic/button/button";
import { Dropdown } from "../generic/dropdown/dropdown";
import { NumberField } from "../generic/number-field/number-field";
import { TextField } from "../generic/text-field/text-field";
import pageStyles from "../generic/page/page.module.css";
import styles from "./calculator.module.css";
import { useAuthSession } from "../auth/auth-session";
import { useCalculator } from "./handlers/use-calculator";
import { usePresets } from "./handlers/use-presets";

export default function Calculator({
  initialForm = emptyCalculatorForm(),
  initialReport = null,
  editingOrderId = null,
  onSaved,
  catalogLoadState,
}) {
  const { roleStatus, role, roleError } = useAuthSession();
  const roleReady = roleStatus === "success";
  const showEquipmentDetails = roleReady && showsEquipmentDetails(role);
  const readinessRole = roleReady ? role : "engineer";

  const presetsState = usePresets();
  const {
    form,
    report,
    catalogState,
    quoteState,
    savedId,
    selectedPresetId,
    actionBusy,
    actionError,
    presetBusy,
    handleSave,
    updateBlock,
    removeBlock,
    addBlock,
    selectPreset,
    changeBinding,
    changeBindingMarkup,
    changeCount,
    changeDescription,
    changePartsMarkup,
    addAdditionalWork,
    changeAdditionalWorks,
  } = useCalculator({
    initialForm,
    initialReport,
    editingOrderId,
    onSaved,
    catalogLoadState,
    presetsState,
  });

  const missingFields = roleReady
    ? calculatorFormMissingFieldLabels(form, readinessRole)
    : [];
  const formReady = roleReady && missingFields.length === 0;
  const [profitHidden, setProfitHidden] = useState(false);

  return (
    <div className={pageStyles.page}>
      <div className={styles.layout}>
        <div className={styles.inputColumn}>
          <div className={styles.heading}>
            <h2>Калькулятор</h2>
            {presetsState.status === "success" &&
              presetsState.references.length > 0 && (
              <Dropdown
                id="calculator-preset"
                label="Пресет"
                value={selectedPresetId}
                onChange={selectPreset}
                disabled={actionBusy || presetBusy}
                emptyOptionLabel="Нет"
                options={presetsState.references.map((row) => ({
                  value: row.order_id,
                  label: row.description
                    ? `${row.name} (${row.description})`
                    : row.name,
                }))}
              />
            )}
            <Button
              type="button"
              onClick={handleSave}
              disabled={actionBusy || presetBusy || !formReady}
            >
              Сохранить
            </Button>
          </div>

          {!roleReady ? (
            roleStatus === "error" ? (
              <div className={styles.errorMessage} role="alert">
                {roleError}
              </div>
            ) : (
              <div className={styles.statusMessage} role="status">
                Загрузка...
              </div>
            )
          ) : (
            <>
              <div className={styles.orderMeta}>
                <div className={styles.orderMetaPrimary}>
                  <NumberField
                    id="order-count"
                    label="Тираж"
                    value={form.count}
                    onChange={changeCount}
                  />
                  <TextField
                    id="order-description"
                    label="Описание"
                    value={form.description}
                    onChange={changeDescription}
                  />
                  <div
                    className={profitHidden ? styles.sensitiveBlur : undefined}
                  >
                    <TextField
                      id="order-parts-markup"
                      label="Наценка"
                      type="number"
                      value={form.partsMarkup}
                      onChange={changePartsMarkup}
                    />
                  </div>
                </div>
                <div className={styles.orderMetaBinding}>
                  <BindingSection
                    binding={form.binding}
                    bindingMarkup={form.bindingMarkup}
                    profitHidden={profitHidden}
                    catalogs={catalogState.catalogs}
                    showEquipmentDetails={showEquipmentDetails}
                    onBindingMarkupChange={changeBindingMarkup}
                    onChange={changeBinding}
                  />
                </div>
              </div>
              <div className={styles.addActions}>
                <Button type="button" onClick={addBlock}>
                  + Блок
                </Button>
                <Button type="button" onClick={addAdditionalWork}>
                  + Работа
                </Button>
              </div>

              {form.blocks.map((block, index) => (
                <BlockSection
                  key={block.clientKey}
                  block={block}
                  index={index}
                  soleBlock={form.blocks.length === 1}
                  catalogs={catalogState.catalogs}
                  showEquipmentDetails={showEquipmentDetails}
                  onChange={(next) => updateBlock(block.clientKey, next)}
                  onRemove={() => removeBlock(block.clientKey)}
                />
              ))}

              <AdditionalWorkSection
                works={form.additionalWorks}
                profitHidden={profitHidden}
                onChange={changeAdditionalWorks}
              />
            </>
          )}
        </div>

        <aside className={styles.outputColumn} aria-label="Результат расчёта">
          {!formReady ? (
            <MissingFieldsView fields={missingFields} />
          ) : (
            <ReportView report={report} profitHidden={profitHidden} />
          )}

          {formReady && quoteState.status === "loading" && (
            <div className={styles.statusMessage} role="status">
              Счёт...
            </div>
          )}

          {actionError && (
            <div className={styles.errorMessage} role="alert">
              {actionError}
            </div>
          )}

          {savedId !== null && (
            <div className={styles.statusMessage} role="status">
              {`Заказ сохранён: ${savedId}`}
            </div>
          )}
        </aside>
      </div>

      {roleReady ? (
        <div className={styles.privacyToggle}>
          <Button
            type="button"
            aria-pressed={profitHidden}
            onClick={() => setProfitHidden((v) => !v)}
          >
            {profitHidden ? "Показать" : "Скрыть"}
          </Button>
        </div>
      ) : null}
    </div>
  );
}
