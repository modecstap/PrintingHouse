import {
  coerceIdField,
  coerceIntegerField,
  coerceMoneyField,
  isCoercibleIdField,
} from "./form-coerce";
import { isLaminationActive } from "./form";

function mapPressSheetToWrite(block) {
  return {
    id: coerceIdField(block.paperSheetId),
    paper: {
      name: String(block.paper?.name ?? ""),
      density: coerceIntegerField(block.paper?.density),
      thickness: coerceMoneyField(block.paper?.thickness),
      price_per_kilo: coerceMoneyField(block.paper?.price_per_kilo),
    },
    format: {
      name: String(block.sheetFormat?.name ?? ""),
      width: coerceIntegerField(block.sheetFormat?.width),
      height: coerceIntegerField(block.sheetFormat?.height),
    },
  };
}

function mapChromaToWrite(block) {
  return {
    name: String(block.chromaName ?? ""),
    cyan: coerceIntegerField(block.cyan),
    magenta: coerceIntegerField(block.magenta),
    yellow: coerceIntegerField(block.yellow),
    black: coerceIntegerField(block.black),
  };
}

function mapCutToWrite(cut) {
  if (
    isCoercibleIdField(cut.cutterId) &&
    isCoercibleIdField(cut.operatorId)
  ) {
    return {
      cutter_id: coerceIdField(cut.cutterId),
      operator_id: coerceIdField(cut.operatorId),
    };
  }
  return null;
}

function mapBlockToWrite(block) {
  const lamination = block.lamination || "DONT";
  return {
    specification: {
      target: {
        name: block.targetManual ? "" : String(block.target.name ?? ""),
        width: coerceIntegerField(block.target.width),
        height: coerceIntegerField(block.target.height),
      },
      paper_type: String(block.paperType ?? ""),
      paper_density: coerceIntegerField(block.paperDensity),
      chroma: mapChromaToWrite(block),
      lamination,
      film_id: isLaminationActive(lamination)
        ? coerceIdField(block.filmId)
        : null,
      die_cut: Boolean(block.dieCut),
      edges: {
        name: String(block.edgesName ?? ""),
        bleeds: coerceIntegerField(block.bleeds),
        spacing: coerceIntegerField(block.spacing),
      },
    },
    count: coerceIntegerField(block.count),
    press_sheet: mapPressSheetToWrite(block),
    print: {
      printer_id: coerceIdField(block.print.printerId),
      operator_id: coerceIdField(block.print.operatorId),
    },
    laminate: isLaminationActive(lamination)
      ? {
          laminator_id: coerceIdField(block.laminate.laminatorId),
          operator_id: coerceIdField(block.laminate.operatorId),
        }
      : null,
    die_cut: block.dieCut
      ? {
          operator_id: coerceIdField(block.dieCutOperation.operatorId),
        }
      : null,
    cut: mapCutToWrite(block.cut),
  };
}

function mapBindingToWrite(binding) {
  const type = String(binding?.type ?? "").trim();
  if (!type) {
    return null;
  }
  const side = String(binding.side ?? "");
  if (type === "STAPLE") {
    return {
      type,
      side,
      staple_id: coerceIdField(binding.stapleId),
      staple_operator_id: coerceIdField(binding.stapleOperatorId),
      staple_binder_id: coerceIdField(binding.stapleBinderId),
      staple_count: coerceIntegerField(binding.stapleCount),
    };
  }
  if (type === "GLUE") {
    return {
      type,
      side,
      glue_id: coerceIdField(binding.glueId),
      glue_operator_id: coerceIdField(binding.glueOperatorId),
      glue_binder_id: coerceIdField(binding.glueBinderId),
    };
  }
  if (type === "SPIRAL") {
    return {
      type,
      side,
      spring_id: coerceIdField(binding.springId),
      spiral_operator_id: coerceIdField(binding.spiralOperatorId),
      spiral_binder_id: coerceIdField(binding.spiralBinderId),
    };
  }
  if (type === "HARDCOVER") {
    return {
      type,
      side,
      salary: coerceMoneyField(binding.salary),
    };
  }
  return { type, side };
}

export function toOrderWrite(form) {
  const binding = mapBindingToWrite(form.binding);
  const product = {
    parts_markup: coerceIntegerField(form.partsMarkup),
    binding_markup: binding
      ? coerceIntegerField(form.bindingMarkup)
      : 0,
    blocks: form.blocks.map(mapBlockToWrite),
    operations: form.additionalWorks.map((work) => ({
      name: work.name,
      price: coerceMoneyField(work.price),
      description: work.description,
      markup: coerceIntegerField(work.markup),
    })),
  };
  if (binding) {
    product.binding = binding;
  }
  return {
    count: coerceIntegerField(form.count),
    description: String(form.description ?? ""),
    product,
  };
}