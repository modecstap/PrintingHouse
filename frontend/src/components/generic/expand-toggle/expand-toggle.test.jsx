import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import ExpandToggle from "./expand-toggle";

describe("ExpandToggle", () => {
  it("should hide children until the toggle is pressed", async () => {
    render(
      <ExpandToggle id="details" aria-label="Подробности">
        <span>Скрытое поле</span>
      </ExpandToggle>,
    );

    expect(screen.queryByText("Скрытое поле")).not.toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Подробности" }));

    expect(screen.getByText("Скрытое поле")).toBeInTheDocument();
  });
});
