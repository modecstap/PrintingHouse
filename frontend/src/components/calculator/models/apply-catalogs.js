import {
  applyChromaCatalogOrManual,
  applyEdgesCatalogOrManual,
  applyTargetCatalogOrManual,
} from "./catalog-or-manual";
import { applyBindingCatalogDefaults } from "./binding-kinds";
import { reconcileLaminationSelections } from "./lamination-compatibility";
import { assignPressSheet, catalogPressSheetRef } from "./form";
import {
  applyBlockOperationCatalogDefaults,
  applyOperationCatalogDefaults,
  isLaminationActive,
} from "./operation-kinds";
import { sheetId } from "./sheet-paper-filters";

export { applyOperationCatalogDefaults };

export function applySheetsCatalogToForm(form, sheets) {
  return {
    ...form,
    blocks: form.blocks.map((block) => {
      const id = sheetId(block.pressSheet, sheets);
      if (!id) {
        return block;
      }
      const sheet = sheets.find((row) => String(row.id) === String(id));
      if (!sheet) {
        return block;
      }
      return assignPressSheet(block, catalogPressSheetRef(sheet));
    }),
  };
}

export function applyBlockCatalogDefaults(block, catalogs) {
  let next = applyTargetCatalogOrManual({ ...block }, catalogs.formats ?? []);
  next = applyEdgesCatalogOrManual(next, catalogs.edges ?? []);
  next = applyChromaCatalogOrManual(next, catalogs.chroma ?? []);
  if (isLaminationActive(next.lamination)) {
    next = reconcileLaminationSelections(next, catalogs);
  }
  return applyBlockOperationCatalogDefaults(next, catalogs);
}

export function applyCatalogDefaultsToForm(form, catalogs) {
  return {
    ...form,
    binding: applyBindingCatalogDefaults(form.binding, catalogs),
    blocks: form.blocks.map((block) =>
      applyBlockCatalogDefaults(block, catalogs),
    ),
  };
}

export function applyCatalogsToForm(formState, catalogs) {
  let next = applyCatalogDefaultsToForm(formState, catalogs);
  if (catalogs.sheets.length > 0) {
    next = applySheetsCatalogToForm(next, catalogs.sheets);
  }
  return next;
}