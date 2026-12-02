import { emptyBlock } from "./form";
import { blockAfterTargetFormatSelect } from "./block-updates";

describe("blockAfterTargetFormatSelect", () => {
  it("returns null when format id is unknown", () => {
    const block = emptyBlock();
    const formatRows = [{ id: "fmt-1", name: "A4", width: 210, height: 297 }];
    expect(blockAfterTargetFormatSelect(block, "missing", formatRows)).toBeNull();
  });
});