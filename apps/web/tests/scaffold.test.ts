import { readFileSync } from "node:fs";
import { expect, test } from "vitest";

test("the web test runner uses the pinned Node version", () => {
  const pin = new URL("../../../.node-version", import.meta.url);
  expect(process.versions.node).toBe(readFileSync(pin, "utf8").trim());
});
