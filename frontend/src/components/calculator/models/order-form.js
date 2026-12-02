import { numberToFormString } from "./form-coerce";
import { mapBindingFieldsFromDto } from "./binding-kinds";
import {
  emptyCut,
  emptyDieCutOperation,
  emptyLaminate,
  emptyPaperFields,
  emptyPrint,
  emptyPressSheet,
  emptySheetFormat,
  newClientKey,
  paperFromSheet,
  sheetFormatFromSheet,
} from "./form";

function mapPrintFromDto(printDto) {
  if (!printDto) {
    return emptyPrint();
  }
  return {
    printerId: numberToFormString(printDto.printer_id),
    operatorId: numberToFormString(printDto.operator_id),
  };
}

function mapLaminateFromDto(laminateDto) {
  if (!laminateDto) {
    return emptyLaminate();
  }
  return {
    laminatorId: numberToFormString(laminateDto.laminator_id),
    operatorId: numberToFormString(laminateDto.operator_id),
  };
}

function mapCutFromDto(cutDto) {
  if (!cutDto) {
    return emptyCut();
  }
  return {
    cutterId: numberToFormString(cutDto.cutter_id),
    operatorId: numberToFormString(cutDto.operator_id),
  };
}

function mapDieCutFromDto(dieCutDto) {
  if (!dieCutDto) {
    return emptyDieCutOperation();
  }
  return {
    operatorId: numberToFormString(dieCutDto.operator_id),
  };
}

function mapChromaFromDto(chroma) {
  const name = chroma?.name ?? "";
  const cyan = chroma?.cyan ?? 0;
  const magenta = chroma?.magenta ?? 0;
  const yellow = chroma?.yellow ?? 0;
  const black = chroma?.black ?? 0;
  return {
    chromaManual: name.trim() === "",
    chromaName: name,
    cyan: chroma?.cyan != null ? numberToFormString(chroma.cyan) : "",
    magenta:
      chroma?.magenta != null ? numberToFormString(chroma.magenta) : "",
    yellow: chroma?.yellow != null ? numberToFormString(chroma.yellow) : "",
    black: chroma?.black != null ? numberToFormString(chroma.black) : "",
  };
}

function mapTargetFromDto(target) {
  const name = target?.name ?? "";
  const width = numberToFormString(target?.width ?? 0);
  const height = numberToFormString(target?.height ?? 0);
  const trimmedName = name.trim();
  return {
    target: { name, width, height },
    targetManual: trimmedName === "",
  };
}

function mapBlockFromDto(block) {
  const specification = block.specification;
  const pressSheet = block.press_sheet;
  const edges = specification.edges;
  return {
    clientKey: newClientKey(),
    count: numberToFormString(block.count),
    ...mapTargetFromDto(specification.target),
    paperType: specification.paper_type ?? "",
    paperDensity:
      specification.paper_density != null
        ? numberToFormString(specification.paper_density)
        : "",
    pressSheet: pressSheet
      ? {
          id: pressSheet.id != null ? numberToFormString(pressSheet.id) : "",
          paper: pressSheet.paper
            ? paperFromSheet(pressSheet)
            : emptyPaperFields(),
          format: pressSheet.format
            ? {
                name: pressSheet.format.name ?? "",
                width: numberToFormString(pressSheet.format.width ?? 0),
                height: numberToFormString(pressSheet.format.height ?? 0),
              }
            : emptySheetFormat(),
        }
      : emptyPressSheet(),
    ...mapChromaFromDto(specification.chroma),
    lamination: specification.lamination ?? "DONT",
    filmId:
      specification.film_id != null
        ? numberToFormString(specification.film_id)
        : "",
    dieCut: Boolean(specification.die_cut),
    edgesManual: (edges?.name ?? "").trim() === "",
    edgesName: edges?.name ?? "",
    bleeds: numberToFormString(edges?.bleeds ?? 0),
    spacing: numberToFormString(edges?.spacing ?? 0),
    print: mapPrintFromDto(block.print),
    laminate: mapLaminateFromDto(block.laminate),
    dieCutOperation: mapDieCutFromDto(block.die_cut),
    cut: mapCutFromDto(block.cut),
  };
}

export function toCalculatorForm(order) {
  const blocks = order.product?.blocks;
  if (!Array.isArray(blocks) || blocks.length === 0) {
    throw new Error("order: product.blocks must not be empty");
  }
  return {
    count: numberToFormString(order.count),
    description: order.description ?? "",
    partsMarkup: numberToFormString(order.product.parts_markup),
    bindingMarkup: numberToFormString(order.product.binding_markup ?? 0),
    binding: mapBindingFieldsFromDto(order.product?.binding),
    blocks: blocks.map(mapBlockFromDto),
    additionalWorks: (order.product.operations ?? []).map((work) => ({
      clientKey: newClientKey(),
      name: work.name,
      price: work.price,
      description: work.description,
      markup: numberToFormString(work.markup),
    })),
  };
}