import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  checkExecution,
  integer,
  readReviews,
  packet,
  markdown,
} from "./review-model.mjs";

const data = JSON.parse(
  readFileSync(new URL("./dist/policy-review-data.json", import.meta.url)),
);
const cases = new Map(data.rows.map((row) => [row.key, row]));
const parity = JSON.parse(
  readFileSync(new URL("./policy-review-parity.json", import.meta.url)),
);

test("all exported contracts agree with the independent Python interpreter, including large signed integers", () => {
  for (const fixture of parity) {
    const actual = checkExecution(cases.get(fixture.key), fixture.assignment);
    assert.deepEqual(
      [
        actual.referenceInput,
        actual.referencePost,
        actual.candidateInput,
        actual.candidatePost,
      ],
      [
        fixture.checks.reference_pre,
        fixture.checks.reference_post,
        fixture.checks.pre,
        fixture.checks.post,
      ],
      fixture.key,
    );
  }
  assert.equal(integer("9007199254740993"), 9007199254740993n);
  assert.throws(() => integer("1.5"));
  assert.throws(() => integer("9".repeat(41)));
});

test("a domain difference survives agreement on the supplied output", () => {
  const row = cases.get("integer:maximum--restrict-input");
  const result = checkExecution(row, { x: "1", y: "0", r: "1" });
  assert.equal(result.referencePost, true);
  assert.equal(result.candidatePost, true);
  assert.equal(result.domainDifference, true);
  assert.equal(result.candidateAllows, false);
});

test("negative modulo follows the original mathematical-integer convention", () => {
  const row = cases.get("integer:next-even--original");
  const result = checkExecution(row, { x: "-3", r: "-2" });
  assert.equal(result.referenceAllows, true);
  assert.equal(result.candidateAllows, true);
});

const selected = cases.get("application:inventory--drop-conjunct");
const saved = {
  sourceSha: selected.sourceSha,
  evidenceSha: selected.evidenceSha,
  decision: "Needs revision",
  note: "Conservation is missing.",
  citation: "counterexample",
  assignment: selected.counterexample,
  revealed: false,
  elapsedSeconds: 12,
  saved: "2026-11-30T00:00:00Z",
};
test("stale evidence, changed citations and malformed personal notes are rejected", () => {
  const wrap = (record) =>
    JSON.stringify({ schema: 1, records: { [selected.key]: record } });
  assert.deepEqual(readReviews(wrap(saved), cases), { [selected.key]: saved });
  assert.throws(() =>
    readReviews(wrap({ ...saved, evidenceSha: "old" }), cases),
  );
  assert.throws(() =>
    readReviews(wrap({ ...saved, note: "x".repeat(2001) }), cases),
  );
  assert.throws(() =>
    readReviews(
      wrap({ ...saved, assignment: { ...saved.assignment, remaining: "999" } }),
      cases,
    ),
  );
  assert.throws(() =>
    readReviews(wrap({ ...saved, citation: "missing" }), cases),
  );
});

test("JSON and Markdown retain source-bound decisions without turning them into study outcomes", () => {
  const result = packet(
    {
      [selected.key]: { ...saved, key: "untrusted", formalResult: "untrusted" },
    },
    cases,
    data.provenance,
    "2026-11-30T00:00:00Z",
  );
  const review = result.reviews[0];
  assert.equal(result.schema, "contract-policy-review/v1");
  assert.equal(review.key, selected.key);
  assert.equal(review.formalResult, "changed");
  assert.equal(review.execution.behaviorDifference, true);
  assert.equal(review.revealed, false);
  assert.equal(review.evidenceSha, selected.evidenceSha);
  assert.deepEqual(review.recordedLocalJudgments, selected.model_judgments);
  const text = markdown(result);
  assert.match(text, /Conservation is missing/);
  assert.ok(text.includes(selected.sourceSha));
  assert.ok(text.includes(selected.evidenceSha));
  assert.match(text, /not production approval/);
});
