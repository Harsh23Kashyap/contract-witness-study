import { revealSection } from "./reading.js?v=e286a45b6b46";
import {
  checkExecution,
  readReviews,
  packet,
  markdown,
} from "./review-model.mjs?v=f055845531d8";

const $ = (id) => document.getElementById(id);
const escape = (value) =>
  String(value).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const storageKey = "contract-policy-reviews-v1";
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const drafts = new Map();
let data,
  rows,
  records = {},
  selected = "application:inventory--drop-conjunct";
let blockedStorage = false,
  step = 0,
  playing = false,
  timer,
  animation,
  undo;

function status(message) {
  $("policy-status").textContent = message;
}
function row() {
  return rows.get(selected);
}
function draft() {
  if (!drafts.has(selected)) {
    const item = row(),
      saved = records[selected];
    const values = saved?.assignment || item.counterexample || item.examples[0];
    drafts.set(selected, {
      values: { ...values },
      citation:
        saved?.citation ||
        (item.counterexample ? "counterexample" : "example1"),
      execution: checkExecution(item, values),
      checked: true,
      decision: saved?.decision || "",
      note: saved?.note || "",
      revealed: saved?.revealed || false,
      formalOpen: false,
      opened: Date.now() - (saved?.elapsedSeconds || 0) * 1000,
    });
  }
  return drafts.get(selected);
}
function playLabel() {
  const button = $("policy-play");
  const paused = document.documentElement.classList.contains("motion-paused");
  button.disabled = reduced.matches || paused;
  button.textContent = reduced.matches
    ? "Reduced motion: use steps"
    : paused
      ? "Motion paused: use steps"
      : playing
        ? "Pause explanation"
        : step === 3
          ? "Replay explanation"
          : step
            ? "Resume explanation"
            : "Play explanation";
}
function stop() {
  playing = false;
  clearTimeout(timer);
  animation?.cancel();
  animation = null;
  playLabel();
}
function renderStep() {
  const text = [
    "Compare the reference and proposed formulas. A textual edit may preserve meaning.",
    "Check the same input against both preconditions. Excluding a legal input is already a difference.",
    "Check each postcondition where its input is legal. This single execution can show a difference, but cannot prove equivalence.",
    "Record your decision and cite this execution. Export it with the original formulas and source hashes.",
  ];
  $("policy-step-description").textContent = `${step + 1} of 4: ${text[step]}`;
  document
    .querySelectorAll("[data-policy-step]")
    .forEach((button) =>
      button.setAttribute(
        "aria-pressed",
        String(Number(button.dataset.policyStep) === step),
      ),
    );
  document
    .querySelectorAll("[data-gate-step]")
    .forEach((element) =>
      element.classList.toggle(
        "active",
        Number(element.dataset.gateStep) <= step,
      ),
    );
  $("policy-previous").disabled = step === 0;
  $("policy-next").disabled = step === 3;
  playLabel();
}
function advance() {
  if (
    !playing ||
    reduced.matches ||
    document.documentElement.classList.contains("motion-paused")
  ) {
    stop();
    return;
  }
  step = Math.min(3, step + 1);
  renderStep();
  const dot = $("policy-gates").querySelector(".gate-dot");
  if (dot && step < 3)
    animation = dot.animate(
      [
        { transform: "translateX(0)" },
        { transform: `translateX(${step === 1 ? 180 : 380}px)` },
      ],
      { duration: 1200, easing: "cubic-bezier(.22,1,.36,1)", fill: "none" },
    );
  if (step === 3) {
    stop();
    return;
  }
  timer = setTimeout(advance, 2400);
}
function taskOptions() {
  const collection = $("policy-collection").value;
  const tasks = new Map(
    data.rows
      .filter((r) => r.collection === collection)
      .map((r) => [r.task, r.title]),
  );
  $("policy-task").innerHTML =
    '<option value="all">All policies / tasks</option>' +
    [...tasks]
      .map(
        ([id, title]) =>
          `<option value="${escape(id)}">${escape(title)}</option>`,
      )
      .join("");
}
function renderList() {
  const collection = $("policy-collection").value,
    task = $("policy-task").value;
  const search = $("policy-search").value.toLowerCase().trim(),
    filter = $("policy-filter").value;
  const items = data.rows.filter(
    (r) =>
      r.collection === collection &&
      (task === "all" || r.task === task) &&
      `${r.title} ${r.operator_label} ${r.pre} ${r.post}`
        .toLowerCase()
        .includes(search) &&
      (filter === "all" ||
        (filter === "reviewed" ? Boolean(records[r.key]) : !records[r.key])),
  );
  $("policy-count").textContent =
    `${items.length} matching changes${items.some((r) => r.key === selected) ? "" : "; selected change remains visible"}`;
  $("policy-list").innerHTML = items.length
    ? items
        .map(
          (r) =>
            `<button data-policy-case="${escape(r.key)}" aria-pressed="${r.key === selected}"><strong>${escape(r.title)}</strong><span>${escape(r.operator_label)}${records[r.key] ? " · Reviewed" : ""}</span></button>`,
        )
        .join("")
    : "<p>No changes match. Clear filters to restore this collection.</p>";
}
function fields() {
  const item = row(),
    state = draft();
  $("policy-fields").innerHTML = [...item.inputs, ...item.outputs]
    .map(
      (name, index) =>
        `<label for="policy-value-${index}">${escape(name)} <span>${item.inputs.includes(name) ? "Input" : "Output"}</span><input id="policy-value-${index}" data-policy-value="${escape(name)}" type="text" inputmode="text" maxlength="42" required value="${escape(state.values[name])}" aria-describedby="policy-input-error" /></label>`,
    )
    .join("");
}
function graph(execution) {
  const gate = (y, label, input, post, allows) =>
    `<g><text x="20" y="${y + 5}">${label}</text><path d="M155 ${y}H235M375 ${y}H425M565 ${y}H635" class="gate-line"/><g data-gate-step="1"><rect x="235" y="${y - 30}" width="140" height="60" rx="8" class="gate-box ${input ? "gate-pass" : "gate-fail"}"/><text class="gate-label" text-anchor="middle" x="305" y="${y + 5}">${input ? "Input accepted" : "Input excluded"}</text></g><g data-gate-step="2"><rect x="425" y="${y - 30}" width="140" height="60" rx="8" class="gate-box ${input ? (post ? "gate-pass" : "gate-fail") : ""}"/><text class="gate-label" text-anchor="middle" x="495" y="${y + 5}">${input ? (post ? "Postcondition true" : "Postcondition false") : "Outside domain"}</text></g><g data-gate-step="3"><rect x="635" y="${y - 30}" width="140" height="60" rx="8" class="gate-box ${allows ? "gate-pass" : "gate-fail"}"/><text text-anchor="middle" x="705" y="${y + 5}">${allows ? "Allowed" : "Rejected"}</text></g></g>`;
  return `<svg viewBox="0 0 800 220" role="img" aria-label="This execution: reference ${execution.referenceAllows ? "allows" : "rejects"}; proposed contract ${execution.candidateAllows ? "allows" : "rejects"}. Exact input and postcondition checks follow in the table."><text x="235" y="25" class="gate-label">Legal input</text><text x="425" y="25" class="gate-label">Permitted output</text><text x="635" y="25" class="gate-label">This execution</text>${gate(80, "Reference", execution.referenceInput, execution.referencePost, execution.referenceAllows)}${gate(175, "Proposed", execution.candidateInput, execution.candidatePost, execution.candidateAllows)}<circle class="gate-dot" cx="155" cy="80" r="5"/><circle class="gate-dot" cx="155" cy="175" r="5"/></svg>`;
}
function renderExecution() {
  const state = draft(),
    result = state.execution;
  $("policy-gates").innerHTML = graph(result);
  const entry = (name, input, post, allows) =>
    `<tr><th scope="row">${name}</th><td>${input ? "Yes" : "No"}</td><td>${input ? (post ? "True" : "False") : "Not applicable: outside domain"}</td><td class="${allows ? "pass" : "fail"}">${allows ? "Allowed" : "Rejected"}</td></tr>`;
  $("policy-ledger").innerHTML =
    entry(
      "Reference",
      result.referenceInput,
      result.referencePost,
      result.referenceAllows,
    ) +
    entry(
      "Proposed",
      result.candidateInput,
      result.candidatePost,
      result.candidateAllows,
    );
  $("policy-ledger-caption").textContent = Object.entries(result.values)
    .map(([name, value]) => `${name} = ${value}`)
    .join(", ");
  const text = result.domainDifference
    ? "The legal input domains disagree here. The output values do not erase that difference."
    : result.behaviorDifference
      ? "Both accept the input, but only one allows this output. This execution distinguishes the contracts."
      : "These contracts agree on this execution. Agreement here does not establish global equivalence.";
  $("policy-execution-conclusion").textContent = state.checked
    ? text
    : "Values have changed. Check this execution before saving; the ledger still shows the previous checked assignment.";
  $("policy-citation").textContent = state.checked
    ? `Cited evidence: ${state.citation === "custom" ? "your checked execution" : state.citation === "counterexample" ? "saved counterexample" : state.citation === "example1" ? "valid reference execution 1" : "valid reference execution 2"}.`
    : "Edited values are not yet checked.";
  $("policy-decision-form").querySelector('[type="submit"]').disabled =
    !state.checked;
  document
    .querySelectorAll("[data-policy-example]")
    .forEach((button) =>
      button.setAttribute(
        "aria-pressed",
        String(button.dataset.policyExample === state.citation),
      ),
    );
  renderStep();
}
function renderFormal() {
  const item = row();
  const names = {
    domain_loss: "Lost legal inputs",
    domain_gain: "New legal inputs",
    extra_behavior: "Extra allowed outputs",
    missing_behavior: "Missing allowed outputs",
  };
  const html = Object.entries(names)
    .map(
      ([key, label]) =>
        `<p><span>${label}</span><strong>${escape(item.checks[key].status.toUpperCase())}</strong></p>`,
    )
    .join("");
  const unresolved = Object.entries(item.checks).filter(
    ([, result]) => result.status === "unknown",
  );
  $("policy-formal-result").innerHTML =
    `<h4>${item.classification === "equivalent" ? "Same encoded guarantee" : "The encoded guarantee changes"}</h4><div class="policy-probes">${html}</div><p>${item.classification === "equivalent" ? "All four difference queries are UNSAT. This is a result about the complete encoded relations, not just the examples above." : "At least one difference query has a checked SAT assignment. That establishes a change relative to this reference, not whether a new policy intent is desirable."}</p>${unresolved.length ? "<p>Auxiliary implementability remains UNKNOWN for this case. Equivalence is a separate question.</p>" : ""}`;
  const labels = {
    formulas: "Formulas only",
    valid_examples: "Two valid executions",
    selected_evidence: "Selected evidence",
  };
  if (Object.keys(item.model_judgments || {}).length) {
    const entries = Object.entries(labels)
      .map(([arm, label]) => {
        const answer = item.model_judgments[arm]?.answer;
        return `<tr><th scope="row">${label}</th><td>${escape(answer?.verdict || "Invalid / missing")}</td><td>${escape(answer?.explanation || "No valid explanation returned.")}</td></tr>`;
      })
      .join("");
    $("policy-formal-result").insertAdjacentHTML(
      "beforeend",
      `<h4>Recorded local model judgments</h4><p>Qwen2.5-Coder 14B, Q4_K_M. These are saved secondary-replication outputs, not live calls. Explanations are model text, not verified reasoning.</p><div class="policy-table-scroll" role="region" aria-label="Saved model judgments for this change" tabindex="0"><table class="policy-truth"><caption>Same comparison, three evidence arms</caption><thead><tr><th scope="col">Arm</th><th scope="col">Model verdict</th><th scope="col">Recorded explanation</th></tr></thead><tbody>${entries}</tbody></table></div>`,
    );
  }
}
function renderCase() {
  stop();
  step = 0;
  const item = row(),
    state = draft();
  $("policy-case-key").textContent =
    `${item.collection === "application" ? "Application policy" : "Integer fixture"} · saved comparison`;
  $("policy-case-title").textContent = `${item.title} / ${item.operator_label}`;
  $("policy-requirement").textContent = item.requirement;
  $("policy-reference").textContent =
    `requires ${item.reference_pre}\nensures ${item.reference_post}`;
  $("policy-candidate").textContent =
    `requires ${item.pre}\nensures ${item.post}`;
  $("policy-text-change").textContent =
    `Precondition text ${item.pre === item.reference_pre ? "unchanged" : "edited"}; postcondition text ${item.post === item.reference_post ? "unchanged" : "edited"}. Textual difference alone does not establish semantic change.`;
  $("policy-examples").innerHTML =
    `${item.counterexample ? '<button data-policy-example="counterexample" aria-pressed="false">Saved counterexample</button>' : ""}<button data-policy-example="example1" aria-pressed="false">Valid reference execution 1</button><button data-policy-example="example2" aria-pressed="false">Valid reference execution 2</button>`;
  fields();
  renderExecution();
  renderFormal();
  $("policy-formal").open = state.formalOpen;
  $("policy-decision").value = state.decision;
  $("policy-note").value = state.note;
  $("policy-input-error").hidden = true;
  updateSaved();
}
function updateSaved() {
  const count = Object.keys(records).length;
  $("policy-saved-count").textContent = count
    ? `${count} saved ${count === 1 ? "review" : "reviews"}, ready to export.`
    : "No saved reviews yet.";
  $("policy-json").disabled = count === 0;
  $("policy-markdown").disabled = count === 0;
  $("policy-remove").disabled = !records[selected];
}
function persist() {
  if (blockedStorage) return;
  try {
    localStorage.setItem(storageKey, JSON.stringify({ schema: 1, records }));
  } catch {
    $("policy-storage").textContent =
      "Saved for this tab only. Export your packet before closing.";
  }
}
function choose(key) {
  if (!rows.has(key)) return;
  revealSection("policy-review");
  selected = key;
  renderList();
  renderCase();
  $("policy-case-title").focus();
  status(`Selected ${row().title}, ${row().operator_label}.`);
}
function useExample(citation) {
  const item = row(),
    state = draft();
  state.values = {
    ...(citation === "counterexample"
      ? item.counterexample
      : item.examples[citation === "example1" ? 0 : 1]),
  };
  state.citation = citation;
  state.execution = checkExecution(item, state.values);
  state.checked = true;
  stop();
  fields();
  renderExecution();
  $("policy-input-error").hidden = true;
}
function download(format) {
  const value = packet(
    records,
    rows,
    data.provenance,
    new Date().toISOString(),
  );
  const text =
    format === "json" ? JSON.stringify(value, null, 2) : markdown(value);
  const href = URL.createObjectURL(
    new Blob([text], {
      type:
        format === "json" ? "application/json" : "text/markdown;charset=utf-8",
    }),
  );
  const anchor = document.createElement("a");
  anchor.href = href;
  anchor.download = `policy-review-${new Date().toISOString().slice(0, 10)}.${format === "json" ? "json" : "md"}`;
  anchor.click();
  setTimeout(() => URL.revokeObjectURL(href), 1000);
  status(
    `Exported ${Object.keys(records).length} personal review${Object.keys(records).length === 1 ? "" : "s"} as ${format === "json" ? "JSON" : "Markdown"}.`,
  );
}
document.addEventListener("click", (event) => {
  if (!rows) return;
  const picked = event.target.closest("[data-policy-case]"),
    example = event.target.closest("[data-policy-example]"),
    stage = event.target.closest("[data-policy-step]");
  const opened = event.target.closest("[data-policy-open]");
  if (opened && rows.has(opened.dataset.policyOpen)) {
    const item = rows.get(opened.dataset.policyOpen);
    $("policy-collection").value = item.collection;
    taskOptions();
    $("policy-search").value = "";
    $("policy-filter").value = "all";
    choose(item.key);
    history.replaceState(null, "", "#policy-review");
  }
  if (picked) choose(picked.dataset.policyCase);
  if (example) useExample(example.dataset.policyExample);
  if (stage) {
    stop();
    step = Number(stage.dataset.policyStep);
    renderStep();
  }
  if (event.target.closest("#policy-previous")) {
    stop();
    step = Math.max(0, step - 1);
    renderStep();
  }
  if (event.target.closest("#policy-next")) {
    stop();
    step = Math.min(3, step + 1);
    renderStep();
  }
  if (event.target.closest("#policy-play")) {
    if (playing) stop();
    else if (
      !reduced.matches &&
      !document.documentElement.classList.contains("motion-paused")
    ) {
      if (step === 3) step = 0;
      playing = true;
      renderStep();
      timer = setTimeout(advance, 2400);
    }
  }
  if (event.target.closest("[data-motion-toggle]")) {
    stop();
    renderStep();
  }
  if (event.target.closest("#policy-clear")) {
    $("policy-task").value = "all";
    $("policy-search").value = "";
    $("policy-filter").value = "all";
    renderList();
    status("Filters cleared for this collection.");
  }
  if (event.target.closest("#policy-remove") && records[selected]) {
    undo = { key: selected, record: records[selected] };
    delete records[selected];
    $("policy-undo").hidden = false;
    persist();
    updateSaved();
    renderList();
    status(`Removed the saved review for ${row().title}. Undo is available.`);
  }
  if (event.target.closest("#policy-undo") && undo) {
    records[undo.key] = undo.record;
    undo = null;
    $("policy-undo").hidden = true;
    persist();
    updateSaved();
    renderList();
    status("Restored the removed review.");
  }
  if (event.target.closest("#policy-json")) download("json");
  if (event.target.closest("#policy-markdown")) download("markdown");
});
document.addEventListener("input", (event) => {
  if (!rows) return;
  if (event.target.id === "policy-search") renderList();
  if (event.target.matches("[data-policy-value]")) {
    stop();
    const state = draft();
    state.values[event.target.dataset.policyValue] = event.target.value;
    state.citation = "custom";
    state.checked = false;
    renderExecution();
  }
  if (event.target.id === "policy-note") draft().note = event.target.value;
});
document.addEventListener("change", (event) => {
  if (!rows) return;
  if (event.target.id === "policy-collection") {
    taskOptions();
    $("policy-search").value = "";
    $("policy-filter").value = "all";
    choose(data.rows.find((r) => r.collection === event.target.value).key);
  }
  if (["policy-task", "policy-filter"].includes(event.target.id)) renderList();
  if (event.target.id === "policy-decision")
    draft().decision = event.target.value;
});
document.addEventListener("submit", (event) => {
  if (!rows) return;
  if (event.target.id === "policy-execution-form") {
    event.preventDefault();
    try {
      const state = draft();
      state.execution = checkExecution(row(), state.values);
      state.checked = true;
      $("policy-input-error").hidden = true;
      document
        .querySelectorAll("[data-policy-value]")
        .forEach((field) => field.removeAttribute("aria-invalid"));
      renderExecution();
      status("Checked this execution against both fixed formulas.");
    } catch (error) {
      $("policy-input-error").hidden = false;
      $("policy-input-error").textContent = error.message;
      const invalid = [
        ...document.querySelectorAll("[data-policy-value]"),
      ].find((field) => !/^[+-]?\d{1,40}$/.test(field.value.trim()));
      if (invalid) {
        invalid.setAttribute("aria-invalid", "true");
        invalid.focus();
      }
    }
  }
  if (event.target.id === "policy-decision-form") {
    event.preventDefault();
    const state = draft();
    if (!state.checked || !$("policy-decision").value) return;
    records[selected] = {
      decision: $("policy-decision").value,
      note: $("policy-note").value,
      citation: state.citation,
      assignment: state.execution.values,
      sourceSha: row().sourceSha,
      evidenceSha: row().evidenceSha,
      revealed: state.revealed,
      elapsedSeconds: Math.max(
        0,
        Math.round((Date.now() - state.opened) / 1000),
      ),
      saved: new Date().toISOString(),
    };
    persist();
    updateSaved();
    renderList();
    status(`Saved your review for ${row().title}.`);
  }
});
document.addEventListener(
  "toggle",
  (event) => {
    if (rows && event.target.id === "policy-formal") {
      draft().formalOpen = event.target.open;
      if (event.target.open) draft().revealed = true;
    }
  },
  true,
);
document.addEventListener("visibilitychange", () => {
  if (rows && document.hidden) stop();
});
reduced.addEventListener("change", () => {
  if (rows) {
    stop();
    renderStep();
  }
});
const observer = new IntersectionObserver((entries) => {
  if (rows && !entries[0].isIntersecting) stop();
});
document.addEventListener("ui-content-restored", () => {
  if (!rows) return;
  stop();
  observer.disconnect();
  observer.observe($("policy-review"));
  $("policy-workspace").inert = false;
  $("policy-collection").value = row().collection;
  taskOptions();
  renderList();
  renderCase();
});
try {
  data = JSON.parse($("policy-data").textContent);
  if (data.schema !== 1 || data.rows.length !== 153)
    throw Error("Incomplete review evidence.");
  rows = new Map(data.rows.map((item) => [item.key, item]));
  try {
    records = readReviews(localStorage.getItem(storageKey), rows);
  } catch {
    blockedStorage = true;
    $("policy-storage").textContent =
      "Previous local reviews could not be read. Their stored value is preserved; new reviews stay in this tab. Export before closing.";
  }
  taskOptions();
  renderList();
  renderCase();
  $("policy-study-status").innerHTML =
    `<p>${escape(data.provenance.primary_status)}</p><p>${escape(data.provenance.local_status)}</p>`;
  $("policy-workspace").inert = false;
  $("policy-load-status").textContent =
    "153 saved comparisons are ready to inspect.";
  observer.observe($("policy-review"));
} catch {
  rows = null;
  $("policy-load-status").textContent =
    "Review evidence could not load. The original study and its downloads remain available below.";
}
