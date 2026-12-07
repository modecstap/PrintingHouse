import {
  formatAccommodates,
  filmOkForLamination,
  filmOkForLaminator,
  filmsForBlock,
  laminatorsForFilm,
} from "./lamination-compatibility";

const matte = { name: "Матовая" };
const gloss = { name: "Глянцевая" };

const rollFilm = {
  id: 1,
  kind: "ROLL",
  name: "roll",
  coating: matte,
  density: 75,
};
const packetFilmLarge = {
  id: 2,
  kind: "PACKET",
  name: "packet",
  coating: matte,
  density: 80,
  format: { name: "A3", width: 320, height: 450 },
};
const packetFilmSmall = {
  id: 3,
  kind: "PACKET",
  name: "small packet",
  coating: matte,
  density: 80,
  format: { name: "card", width: 100, height: 150 },
};
const rollFilmGloss = {
  id: 4,
  kind: "ROLL",
  name: "roll gloss",
  coating: gloss,
  density: 75,
};
const rollFilmHeavy = {
  id: 5,
  kind: "ROLL",
  name: "roll heavy",
  coating: matte,
  density: 125,
};

const rollLaminator = { id: 10, kind: "ROLL", name: "roll lam" };
const packetLaminator = { id: 11, kind: "PACKET", name: "packet lam" };

function block(overrides = {}) {
  return {
    lamination: "ONE_ONE",
    target: { name: "", width: "210", height: "297" },
    laminate: { laminatorId: "", operatorId: "" },
    filmId: "",
    ...overrides,
  };
}

describe("lamination compatibility", () => {
  describe("formatAccommodates", () => {
    it("should fit inner without rotation when outer is larger", () => {
      expect(
        formatAccommodates(
          { width: 300, height: 400 },
          { width: 100, height: 200 },
        ),
      ).toBe(true);
    });

    it("should fit inner only when outer is rotated", () => {
      expect(
        formatAccommodates(
          { width: 200, height: 120 },
          { width: 110, height: 180 },
        ),
      ).toBe(true);
    });

    it("should allow equal width and height", () => {
      expect(
        formatAccommodates(
          { width: 210, height: 297 },
          { width: 210, height: 297 },
        ),
      ).toBe(true);
    });

    it("should reject inner too large in both orientations", () => {
      expect(
        formatAccommodates(
          { width: 200, height: 100 },
          { width: 150, height: 250 },
        ),
      ).toBe(false);
    });
  });

  describe("filmOkForLamination", () => {
    it("should allow roll film for ONE_ZERO and ONE_ONE", () => {
      expect(filmOkForLamination(rollFilm, "ONE_ZERO")).toBe(true);
      expect(filmOkForLamination(rollFilm, "ONE_ONE")).toBe(true);
    });

    it("should allow packet film only for ONE_ONE", () => {
      expect(filmOkForLamination(packetFilmLarge, "ONE_ONE")).toBe(true);
      expect(filmOkForLamination(packetFilmLarge, "ONE_ZERO")).toBe(false);
    });
  });

  describe("filmOkForLaminator", () => {
    it("should require matching kind", () => {
      expect(filmOkForLaminator(rollFilm, rollLaminator)).toBe(true);
      expect(filmOkForLaminator(rollFilm, packetLaminator)).toBe(false);
      expect(filmOkForLaminator(packetFilmLarge, packetLaminator)).toBe(true);
    });
  });

  describe("filmsForBlock", () => {
    it("should exclude packet films when lamination is ONE_ZERO", () => {
      const films = [rollFilm, packetFilmLarge];
      expect(
        filmsForBlock(films, block({ lamination: "ONE_ZERO" })),
      ).toEqual([rollFilm]);
    });

    it("should keep packet films when target size is not set yet", () => {
      const films = [rollFilm, packetFilmLarge];
      expect(
        filmsForBlock(
          films,
          block({
            target: { name: "", width: "0", height: "0" },
          }),
        ),
      ).toEqual([rollFilm, packetFilmLarge]);
    });

    it("should drop packet film smaller than target", () => {
      const films = [rollFilm, packetFilmSmall, packetFilmLarge];
      expect(
        filmsForBlock(films, block()),
      ).toEqual([rollFilm, packetFilmLarge]);
    });

    it("should filter by selected film kind", () => {
      const films = [rollFilm, packetFilmLarge];
      expect(
        filmsForBlock(
          films,
          block({
            filmKind: "PACKET",
          }),
        ),
      ).toEqual([packetFilmLarge]);
    });

    it("should filter by selected film coating", () => {
      const films = [rollFilm, rollFilmGloss];
      expect(
        filmsForBlock(
          films,
          block({
            filmKind: "ROLL",
            filmCoating: "Глянцевая",
          }),
        ),
      ).toEqual([rollFilmGloss]);
    });

    it("should filter by selected film density", () => {
      const films = [rollFilm, rollFilmHeavy];
      expect(
        filmsForBlock(
          films,
          block({
            filmKind: "ROLL",
            filmCoating: "Матовая",
            filmDensity: "125",
          }),
        ),
      ).toEqual([rollFilmHeavy]);
    });
  });

  describe("laminatorsForFilm", () => {
    it("should return laminators of the same kind as the film", () => {
      expect(
        laminatorsForFilm(
          [rollLaminator, packetLaminator],
          packetFilmLarge,
          "ONE_ONE",
        ),
      ).toEqual([packetLaminator]);
    });

    it("should return only roll laminators when no film and ONE_ZERO", () => {
      expect(
        laminatorsForFilm(
          [rollLaminator, packetLaminator],
          null,
          "ONE_ZERO",
        ),
      ).toEqual([rollLaminator]);
    });

    it("should return all laminators when no film and ONE_ONE", () => {
      expect(
        laminatorsForFilm(
          [rollLaminator, packetLaminator],
          null,
          "ONE_ONE",
        ),
      ).toEqual([rollLaminator, packetLaminator]);
    });
  });
});