import { emptyBlock } from "./form";
import {
  blockAfterFilmSelect,
  blockAfterLaminationChange,
  blockAfterTargetFormatSelect,
} from "./block-updates";

const rollFilm = { id: 1, kind: "ROLL", name: "roll" };
const packetFilm = {
  id: 2,
  kind: "PACKET",
  name: "packet",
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