import {
  isValidDecimalInputMax2Frac,
  normalizeDecimalInputForApi,
} from "../../../lib/parse-decimal-input";

export {
  toPrinter,
  toLaminator,
  toCutter,
  toOperator,
  toSheet,
  toFilm,
  toSpring,
  toFormat,
  toEdges,
  toChroma,
  toPrinterList,
  toLaminatorList,
  toCutterList,
  toOperatorList,
  toSheetList,
  toFilmList,
  toSpringList,
  toFormatList,
  toEdgesList,
  toChromaList,
  toNamedPriceList,
  toStartupMachineList,
} from "../../../lib/catalog-parsers";

export function toJsonDecimal(value) {
  if (typeof value === "string") {
    const trimmed = value.trim();
    if (isValidDecimalInputMax2Frac(trimmed)) {
      return Number(normalizeDecimalInputForApi(trimmed));
    }
    return trimmed;
  }
  return value;
}
