import { emptyBlock } from "./form";
import {
  blockAfterFilmCoatingChange,
  blockAfterFilmDensityChange,
  blockAfterFilmKindChange,
  blockAfterFilmSelect,
  blockAfterLaminationChange,
  blockAfterTargetFormatSelect,
} from "./block-updates";

const matte = { name: "Матовая" };

const rollFilm = {
  id: 1,
  kind: "ROLL",
  name: "roll",
  coating: matte,
  density: 75,
};
const packetFilm = {
  id: 2,
  kind: "PACKET",
  name: "packet",
  coating: matte,
  density: 80,
  format: { name: "A3", width: 320, height: 450 },
};

const rollLaminator = { id: 10, kind: "ROLL", name: "roll lam" };
const packetLaminator = { id: 11, kind: "PACKET", name: "packet lam" };

const catalogs = {
  films: [rollFilm, packetFilm],
  laminators: [rollLaminator, packetLaminator],
  laminatorOperators: [],
};

describe("blockAfterTargetFormatSelect", () => {
  it("returns null when format id is unknown", () => {
    const block = emptyBlock();
    const formatRows = [{ id: "fmt-1", name: "A4", width: 210, height: 297 }];
    expect(blockAfterTargetFormatSelect(block, "missing", formatRows)).toBeNull();
  });
});

describe("blockAfterFilmKindChange", () => {
  it("should pick first roll film and laminator when selecting roll kind", () => {
    const block = {
      ...emptyBlock(),
      lamination: "ONE_ONE",
      filmKind: "",
      filmId: "",
      laminate: { laminatorId: "", operatorId: "" },
    };
    const next = blockAfterFilmKindChange(block, "ROLL", catalogs);
    expect(next.filmKind).toBe("ROLL");
    expect(next.filmCoating).toBe("Матовая");
    expect(next.filmId).toBe(String(rollFilm.id));
    expect(next.laminate.laminatorId).toBe(String(rollLaminator.id));
  });

  it("should clear film and laminator when film kind is cleared", () => {
    const block = {
      ...emptyBlock(),
      lamination: "ONE_ZERO",
      filmKind: "ROLL",
      filmId: String(rollFilm.id),
      laminate: { laminatorId: String(rollLaminator.id), operatorId: "" },
    };
    const next = blockAfterFilmKindChange(block, "", catalogs);
    expect(next.filmKind).toBe("");
    expect(next.filmId).toBe("");
    expect(next.laminate.laminatorId).toBe("");
  });
});

describe("blockAfterFilmCoatingChange", () => {
  it("should pick density but not film when selecting coating", () => {
    const block = {
      ...emptyBlock(),
      lamination: "ONE_ZERO",
      filmKind: "ROLL",
      filmCoating: "",
      filmId: "",
      laminate: { laminatorId: "", operatorId: "" },
    };
    const next = blockAfterFilmCoatingChange(block, "Матовая", catalogs);
    expect(next.filmCoating).toBe("Матовая");
    expect(next.filmDensity).toBe("75");
    expect(next.filmId).toBe(String(rollFilm.id));
    expect(next.laminate.laminatorId).toBe(String(rollLaminator.id));
  });
});

describe("blockAfterFilmDensityChange", () => {
  it("should pick first matching film when selecting density", () => {
    const block = {
      ...emptyBlock(),
      lamination: "ONE_ZERO",
      filmKind: "ROLL",
      filmCoating: "Матовая",
      filmDensity: "",
      filmId: "",
      laminate: { laminatorId: "", operatorId: "" },
    };
    const next = blockAfterFilmDensityChange(block, "75", catalogs);
    expect(next.filmDensity).toBe("75");
    expect(next.filmId).toBe(String(rollFilm.id));
    expect(next.laminate.laminatorId).toBe(String(rollLaminator.id));
  });
});

describe("blockAfterFilmSelect", () => {
  it("should set ONE_ONE and packet laminator when selecting packet film", () => {
    const block = {
      ...emptyBlock(),
      lamination: "ONE_ZERO",
      filmId: String(rollFilm.id),
      laminate: { laminatorId: String(rollLaminator.id), operatorId: "" },
    };
    const next = blockAfterFilmSelect(block, String(packetFilm.id), catalogs);
    expect(next.lamination).toBe("ONE_ONE");
    expect(next.filmId).toBe(String(packetFilm.id));
    expect(next.laminate.laminatorId).toBe(String(packetLaminator.id));
  });
});

describe("blockAfterLaminationChange", () => {
  it("should drop packet film when switching to ONE_ZERO", () => {
    const block = {
      ...emptyBlock(),
      lamination: "ONE_ONE",
      filmId: String(packetFilm.id),
      laminate: { laminatorId: String(packetLaminator.id), operatorId: "" },
    };
    const next = blockAfterLaminationChange(block, "ONE_ZERO", catalogs);
    expect(next.filmId).toBe(String(rollFilm.id));
    expect(next.laminate.laminatorId).toBe(String(rollLaminator.id));
  });
});