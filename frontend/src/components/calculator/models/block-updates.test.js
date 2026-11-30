import { emptyBlock } from "./form";
import {
  blockAfterTargetFormatSelect,
  resolveFilmId,
} from "./block-updates";

describe("resolveFilmId", () => {
  const films = [
    { id: 10, name: "матовая", price: "5", density: 30 },
    { id: 11, name: "глянцевая", price: "6", density: 40 },
  ];

  it("returns the id when filmId is set", () => {
    expect(resolveFilmId("10", emptyBlock().film, films)).toBe("10");
  });

  it("matches catalog row by name, price, and density", () => {
    const film = { name: "глянцевая", price: "6", density: "40" };
    expect(resolveFilmId("", film, films)).toBe("11");
  });

  it("returns empty string when no catalog row matches", () => {
    const film = { name: "другая", price: "0", density: "0" };
    expect(resolveFilmId("", film, films)).toBe("");
  });
});

describe("blockAfterTargetFormatSelect", () => {
  it("returns null when format id is unknown", () => {
    const block = emptyBlock();
    const formatRows = [{ id: "fmt-1", name: "A4", width: 210, height: 297 }];
    expect(blockAfterTargetFormatSelect(block, "missing", formatRows)).toBeNull();
  });
});