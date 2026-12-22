import { toCurrentUserRole } from "./current-user-role";

describe("toCurrentUserRole", () => {
  it.each([
    ["sales-manager", "sales-manager"],
    ["engineer", "engineer"],
    ["unassigned", "unassigned"],
  ])("should return %s when role is %s", (role, expected) => {
    expect(toCurrentUserRole({ role })).toBe(expected);
  });

  it("should throw when role is unknown", () => {
    expect(() => toCurrentUserRole({ role: "admin" })).toThrow(
      "currentUserRole: role must be sales-manager, engineer, or unassigned",
    );
  });

  it("should throw when role field is missing", () => {
    expect(() => toCurrentUserRole({})).toThrow(
      "currentUserRole: role must be sales-manager, engineer, or unassigned",
    );
  });
});