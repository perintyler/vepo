import { it, expect } from "vitest";
import { message, revision } from "@fixture/sdk/logging";

it("loads the selected SDK from the workspace", () => {
  expect(message).toBe("example");
  expect(revision).toBe(process.env.EXPECTED);
});
