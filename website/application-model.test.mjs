import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { inventoryPolicy } from "./application-model.mjs";

test("inventory simulator agrees with the independently generated finite policy grid", () => {
  const data = JSON.parse(
    readFileSync(new URL("../results/applications.json", import.meta.url)),
  );
  for (const row of data.inventory_replay)
    for (const mode of ["full", "missing-update", "restricted-input"]) {
      const actual = inventoryPolicy(
        row.stock,
        row.request,
        row.remaining,
        mode,
      );
      assert.equal(actual.candidate, row[mode], JSON.stringify({ row, mode }));
      assert.equal(actual.reference, row.full);
    }
});

test("a missing update admits the wrong remaining stock and scope narrowing refuses a valid request", () => {
  assert.deepEqual(inventoryPolicy(8, 3, 8, "missing-update"), {
    reference: false,
    candidate: true,
    expected: 5,
  });
  assert.deepEqual(inventoryPolicy(8, 3, 5, "restricted-input"), {
    reference: true,
    candidate: false,
    expected: 5,
  });
  assert.equal(inventoryPolicy(2, 3, 0, "missing-update").candidate, false);
});
