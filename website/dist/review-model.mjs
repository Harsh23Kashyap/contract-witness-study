export const decisions = [
  "Needs revision",
  "Equivalent change",
  "Needs intent review",
];

export function integer(value) {
  if (!/^[+-]?\d{1,40}$/.test(String(value).trim()))
    throw Error("Enter a signed whole number with at most 40 digits.");
  return BigInt(String(value).trim());
}

export function evaluate(node, values) {
  const [kind, ...args] = node;
  const run = (item) => evaluate(item, values);
  if (kind === "integer") return BigInt(args[0]);
  if (kind === "boolean") return args[0];
  if (kind === "variable") {
    if (!(args[0] in values)) throw Error(`Missing ${args[0]}.`);
    return integer(values[args[0]]);
  }
  if (kind === "not") return !run(args[0]);
  if (kind === "negative") return -run(args[0]);
  if (kind === "and") return args.every((item) => Boolean(run(item)));
  if (kind === "or") return args.some((item) => Boolean(run(item)));
  if (kind === "if") return run(args[0]) ? run(args[1]) : run(args[2]);
  const left = run(args[0]),
    right = run(args[1]);
  switch (kind) {
    case "add":
      return left + right;
    case "subtract":
      return left - right;
    case "multiply":
      return left * right;
    case "modulo":
      if (right <= 0n)
        throw Error("This checker requires a positive modulo divisor.");
      return ((left % right) + right) % right;
    case "equal":
      return left === right;
    case "not_equal":
      return left !== right;
    case "less":
      return left < right;
    case "less_equal":
      return left <= right;
    case "greater":
      return left > right;
    case "greater_equal":
      return left >= right;
    default:
      throw Error("Unsupported saved expression.");
  }
}

export function checkExecution(row, assignment) {
  const names = [...row.inputs, ...row.outputs];
  if (
    Object.keys(assignment).length !== names.length ||
    names.some((name) => !(name in assignment))
  )
    throw Error("Supply every input and output for this contract.");
  const values = Object.fromEntries(
    names.map((name) => [name, integer(assignment[name]).toString()]),
  );
  const checks = Object.fromEntries(
    Object.entries(row.ast).map(([name, tree]) => [
      name,
      Boolean(evaluate(tree, values)),
    ]),
  );
  return {
    values,
    referenceInput: checks.reference_pre,
    candidateInput: checks.pre,
    referencePost: checks.reference_post,
    candidatePost: checks.post,
    referenceAllows: checks.reference_pre && checks.reference_post,
    candidateAllows: checks.pre && checks.post,
    domainDifference: checks.reference_pre !== checks.pre,
    behaviorDifference:
      checks.reference_pre &&
      checks.pre &&
      checks.reference_post !== checks.post,
  };
}

export function readReviews(raw, rows) {
  if (!raw) return {};
  const value = JSON.parse(raw);
  if (
    value.schema !== 1 ||
    !value.records ||
    typeof value.records !== "object" ||
    Array.isArray(value.records)
  )
    throw Error("Unsupported saved review data.");
  for (const [key, record] of Object.entries(value.records)) {
    const row = rows.get(key);
    if (
      !row ||
      !record ||
      record.sourceSha !== row.sourceSha ||
      record.evidenceSha !== row.evidenceSha ||
      !decisions.includes(record.decision) ||
      typeof record.note !== "string" ||
      record.note.length > 2000 ||
      typeof record.revealed !== "boolean" ||
      !Number.isFinite(record.elapsedSeconds) ||
      record.elapsedSeconds < 0
    )
      throw Error("Saved review does not match this evidence.");
    checkExecution(row, record.assignment);
    if (
      !["counterexample", "example1", "example2", "custom"].includes(
        record.citation,
      ) ||
      (record.citation === "counterexample" && !row.counterexample)
    )
      throw Error("Unknown cited execution.");
    if (record.citation !== "custom") {
      const expected =
        record.citation === "counterexample"
          ? row.counterexample
          : row.examples[record.citation === "example1" ? 0 : 1];
      if (
        [...row.inputs, ...row.outputs].some(
          (name) =>
            integer(record.assignment[name]) !== integer(expected[name]),
        )
      )
        throw Error("Saved citation does not match its execution.");
    }
  }
  return value.records;
}

export function packet(records, rows, provenance, created) {
  return {
    schema: "contract-policy-review/v1",
    created,
    provenance,
    scope:
      "Personal reviews of authored policy fixtures. Excluded from study/model scores; not production approval.",
    reviews: Object.entries(records).map(([key, record]) => {
      const row = rows.get(key);
      if (!row) throw Error("Unknown contract.");
      return {
        key,
        title: row.title,
        requirement: row.requirement,
        decision: record.decision,
        note: record.note,
        citation: record.citation,
        assignment: record.assignment,
        sourceSha: record.sourceSha,
        evidenceSha: record.evidenceSha,
        revealed: record.revealed,
        elapsedSeconds: record.elapsedSeconds,
        saved: record.saved,
        reference: { pre: row.reference_pre, post: row.reference_post },
        candidate: { pre: row.pre, post: row.post },
        execution: checkExecution(row, record.assignment),
        formalResult: row.classification,
        formalChecks: row.checks,
        recordedLocalJudgments: row.model_judgments || {},
      };
    }),
  };
}

export function markdown(value) {
  const text = [
    "# Policy-change review",
    "",
    value.scope,
    "",
    `Created: ${value.created}`,
    "",
  ];
  for (const row of value.reviews) {
    text.push(
      `## ${row.title}`,
      "",
      `Case: ${row.key}`,
      `Reviewer decision: ${row.decision}`,
      `Source SHA-256: ${row.sourceSha}`,
      `Case evidence SHA-256: ${row.evidenceSha}`,
      "",
      row.requirement,
      "",
      "Reference:",
      "```text",
      `requires ${row.reference.pre}`,
      `ensures ${row.reference.post}`,
      "```",
      "",
      "Candidate:",
      "```text",
      `requires ${row.candidate.pre}`,
      `ensures ${row.candidate.post}`,
      "```",
      "",
      `Cited execution: ${row.citation}`,
      "```json",
      JSON.stringify(row.execution, null, 2),
      "```",
      "",
      `Saved global formal result: ${row.formalResult}`,
      `Formal/model results revealed before saving: ${row.revealed ? "yes" : "no"}`,
      `Elapsed since first selection: ${row.elapsedSeconds} seconds (includes idle time and other cases; not a usability measure).`,
      "",
      "Reviewer note:",
      row.note || "No note.",
      "",
      "Recorded local judgments (secondary replication; explanations are unverified model text):",
      "```json",
      JSON.stringify(row.recordedLocalJudgments, null, 2),
      "```",
      "",
    );
  }
  text.push(
    "## Provenance",
    "",
    "```json",
    JSON.stringify(value.provenance, null, 2),
    "```",
    "",
  );
  return text.join("\n");
}
