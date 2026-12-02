import { coerceJsonInt } from "../../../lib/coerce-json-int";
import { coerceMoneyField, isCoercibleIdField } from "./form-coerce";
import { mapBindingKindToWrite } from "./binding-kinds";
import { isLaminationActive, pressSheetWriteFields } from "./form";

function mapPressSheetToWrite(block, sheets) {
  const { id, paper, format } = pressSheetWriteFields(block.pressSheet, sheets);
  return {
    id: coerceJsonInt(id),
    paper: {
      name: String(paper?.name ?? ""),
      density: coerceJsonInt(paper?.density),
      thickness: coerceMoneyField(paper?.thickness),
      price_per_kilo: coerceMoneyField(paper?.price_per_kilo),
    },
    format: {
      name: String(format?.name ?? ""),
      width: coerceJsonInt(format?.width),
      height: coerceJsonInt(format?.height),
    },
  };
}

function mapChromaToWrite(block) {
  return {
    name: String(block.chromaName ?? ""),
    cyan: coerceJsonInt(block.cyan),
    magenta: coerceJsonInt(block.magenta),
    yellow: coerceJsonInt(block.yellow),
    black: coerceJsonInt(block.black),
  };
}

function mapCutToWrite(cut) {
  if (
    isCoercibleIdField(cut.cutterId) &&
    isCoercibleIdField(cut.operatorId)
  ) {
    return {
      cutter_id: coerceJsonInt(cut.cutterId),
      operator_id: coerceJsonInt(cut.operatorId),
    };
  }
  return null;
}

function mapBlockToWrite(block, sheets) {
  const lamination = block.lamination || "DONT";
  return {
    specification: {
      target: {
        name: block.targetManual ? "" : String(block.target.name ?? ""),
        width: coerceJsonInt(block.target.width),
        height: coerceJsonInt(block.target.height),
      },
      paper_type: String(block.paperType ?? ""),
      paper_density: coerceJsonInt(block.paperDensity),
      chroma: mapChromaToWrite(block),
      lamination,
      film_id: isLaminationActive(lamination)
        ? coerceJsonInt(block.filmId)
        : null,
      die_cut: Boolean(block.dieCut),
      edges: {
        name: String(block.edgesName ?? ""),
        bleeds: coerceJsonInt(block.bleeds),
        spacing: coerceJsonInt(block.spacing),
      },
    },
    count: coerceJsonInt(block.count),
    press_sheet: mapPressSheetToWrite(block, sheets),
    print: {
      printer_id: coerceJsonInt(block.print.printerId),
      operator_id: coerceJsonInt(block.print.operatorId),
    },
    laminate: isLaminationActive(lamination)
      ? {
          laminator_id: coerceJsonInt(block.laminate.laminatorId),
          operator_id: coerceJsonInt(block.laminate.operatorId),
        }
      : null,
    die_cut: block.dieCut
      ? {
          operator_id: coerceJsonInt(block.dieCutOperation.operatorId),
        }
      : null,
    cut: mapCutToWrite(block.cut),
  };
}

export function toOrderWrite(form, sheets) {
  const binding = mapBindingKindToWrite(form.binding);
  const product = {
    parts_markup: coerceJsonInt(form.partsMarkup),
    binding_markup: binding
      ? coerceJsonInt(form.bindingMarkup)
      : 0,
    blocks: form.blocks.map((block) => mapBlockToWrite(block, sheets)),
    operations: form.additionalWorks.map((work) => ({
      name: work.name,
      price: coerceMoneyField(work.price),
      description: work.description,
      markup: coerceJsonInt(work.markup),
    })),
  };
  if (binding) {
    product.binding = binding;
  }
  return {
    count: coerceJsonInt(form.count),
    description: String(form.description ?? ""),
    product,
  };
}