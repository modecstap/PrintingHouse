import {
  applyChromaCatalogOrManual,
  applyEdgesCatalogOrManual,
  applyTargetCatalogOrManual,
} from "./catalog-or-manual";
import {
  assignPressSheet,
  catalogFirstId,
  catalogPressSheetRef,
  emptyBinding,
  isLaminationActive,
} from "./form";
import { sheetId } from "./sheet-paper-filters";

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

export function applyOperationCatalogDefaults(step, operation, catalogs, block) {
  if (step === "print") {
    return {
      ...operation,
      printerId: operation.printerId || catalogFirstId(catalogs.printers),
      operatorId:
        operation.operatorId || catalogFirstId(catalogs.pressOperators),
    };
  }
  if (step === "laminate") {
    if (!isLaminationActive(block?.lamination)) {
      return operation;
    }
    return {
      ...operation,
      laminatorId:
        operation.laminatorId || catalogFirstId(catalogs.laminators),
      operatorId:
        operation.operatorId || catalogFirstId(catalogs.laminatorOperators),
    };
  }
  if (step === "cut") {
    return {
      ...operation,
      cutterId: operation.cutterId || catalogFirstId(catalogs.cutters),
      operatorId:
        operation.operatorId || catalogFirstId(catalogs.cutterOperators),
    };
  }
  if (step === "die_cut") {
    if (!block?.dieCut) {
      return operation;
    }
    return {
      ...operation,
      operatorId:
        operation.operatorId || catalogFirstId(catalogs.dieCutOperators),
    };
  }
  return operation;
}

export function applyBlockCatalogDefaults(block, catalogs) {
  let next = applyTargetCatalogOrManual({ ...block }, catalogs.formats ?? []);
  next = applyEdgesCatalogOrManual(next, catalogs.edges ?? []);
  next = applyChromaCatalogOrManual(next, catalogs.chroma ?? []);
  if (isLaminationActive(next.lamination)) {
    next = {
      ...next,
      filmId: next.filmId || catalogFirstId(catalogs.films),
    };
  }
  return {
    ...next,
    print: applyOperationCatalogDefaults("print", next.print, catalogs, next),
    cut: applyOperationCatalogDefaults("cut", next.cut, catalogs, next),
    laminate: applyOperationCatalogDefaults(
      "laminate",
      next.laminate,
      catalogs,
      next,
    ),
    dieCutOperation: applyOperationCatalogDefaults(
      "die_cut",
      next.dieCutOperation,
      catalogs,
      next,
    ),
  };
}

function applyBindingCatalogDefaults(binding, catalogs) {
  const base = binding ?? emptyBinding();
  const type = base.type;
  if (type === "STAPLE") {
    return {
      ...base,
      stapleId: base.stapleId || catalogFirstId(catalogs?.staples),
      stapleOperatorId:
        base.stapleOperatorId || catalogFirstId(catalogs?.stapleOperators),
      stapleBinderId:
        base.stapleBinderId || catalogFirstId(catalogs?.stapleBinders),
    };
  }
  if (type === "GLUE") {
    return {
      ...base,
      glueId: base.glueId || catalogFirstId(catalogs?.glues),
      glueOperatorId:
        base.glueOperatorId || catalogFirstId(catalogs?.glueOperators),
      glueBinderId: base.glueBinderId || catalogFirstId(catalogs?.glueBinders),
    };
  }
  if (type === "SPIRAL") {
    return {
      ...base,
      springId: base.springId || catalogFirstId(catalogs?.springs),
      spiralOperatorId:
        base.spiralOperatorId || catalogFirstId(catalogs?.spiralOperators),
      spiralBinderId:
        base.spiralBinderId || catalogFirstId(catalogs?.spiralBinders),
    };
  }
  return base;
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