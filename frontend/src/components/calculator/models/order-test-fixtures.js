import { emptyBinding } from "./form";

export const sampleWriteJson = {
  count: 10,
  description: "Визитки",
  product: {
    parts_markup: 30,
    binding_markup: 0,
    blocks: [
      {
        specification: {
          target: { name: "Визитка", width: 90, height: 50 },
          paper_type: "Мелованная",
          paper_density: 150,
          chroma: {
            name: "4+0",
            cyan: 100,
            magenta: 100,
            yellow: 100,
            black: 100,
          },
          lamination: "ONE_ZERO",
          film_id: 2,
          die_cut: true,
          edges: { name: "", bleeds: 2, spacing: 0 },
        },
        count: 2,
        press_sheet: {
          id: 1,
          paper: {
            name: "Мелованная",
            density: 150,
            thickness: "1",
            price_per_kilo: "80.50",
          },
          format: { name: "SRA3", width: 320, height: 450 },
        },
        print: { printer_id: 1, operator_id: 4 },
        laminate: { laminator_id: 2, operator_id: 5 },
        die_cut: { operator_id: 7 },
        cut: { cutter_id: 3, operator_id: 6 },
      },
    ],
    operations: [
      { name: "Сборка", price: "10.00", description: "Вручную", markup: 15 },
    ],
  },
};

export function sampleForm() {
  return {
    count: "10",
    description: "Визитки",
    partsMarkup: "30",
    bindingMarkup: "0",
    binding: emptyBinding(),
    blocks: [
      {
        clientKey: "block-key",
        count: "2",
        target: { name: "Визитка", width: "90", height: "50" },
        targetFormatId: "Визитка\u241f50\u241f90",
        targetManual: false,
        paperType: "Мелованная",
        paperDensity: "150",
        pressSheet: {
          id: "1",
          paper: {
            name: "Мелованная",
            density: "150",
            thickness: "1",
            price_per_kilo: "80.50",
          },
          format: { name: "SRA3", width: "320", height: "450" },
        },
        chromaCatalogId: "4+0\u241f100\u241f100\u241f100\u241f100",
        chromaName: "4+0",
        chromaManual: false,
        cyan: "100",
        magenta: "100",
        yellow: "100",
        black: "100",
        lamination: "ONE_ZERO",
        filmId: "2",
        film: { name: "Глянец", price: "3.00", density: "25" },
        dieCut: true,
        bleeds: "2",
        spacing: "0",
        edgesCatalogId: "",
        edgesName: "",
        edgesManual: true,
        print: { printerId: "1", operatorId: "4" },
        laminate: { laminatorId: "2", operatorId: "5" },
        cut: { cutterId: "3", operatorId: "6" },
        dieCutOperation: { operatorId: "7" },
      },
    ],
    additionalWorks: [
      {
        clientKey: "work-key",
        name: "Сборка",
        price: "10.00",
        description: "Вручную",
        markup: "15",
      },
    ],
  };
}