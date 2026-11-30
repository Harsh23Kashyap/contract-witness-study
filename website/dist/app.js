import { revealSection } from "./reading.js?v=e286a45b6b46";
const data = JSON.parse(document.querySelector("#study-data").textContent);
const rows = new Map(data.rows.map((row) => [row.id, row]));
const $ = (id) => document.getElementById(id);
const escape = (value) =>
  String(value).replace(
    /[&<>"']/g,
    (char) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        char
      ],
  );
const probeNames = {
  extra_behavior: "Extra output",
  missing_behavior: "Missing output",
  domain_loss: "Lost input",
  domain_gain: "New input",
  outputless_input: "Input with no valid output",
  domain_satisfiable: "Any legal input",
};
const explanations = {
  extra_behavior:
    "The candidate permits this output, but the reference rejects it. Both accept the input.",
  missing_behavior:
    "The reference permits this output, but the candidate rejects it. Both accept the input.",
  domain_loss:
    "The reference accepts this input. The candidate excludes it, regardless of the output.",
  domain_gain:
    "The candidate admits this input outside the reference’s legal input domain.",
  outputless_input:
    "The candidate admits this input, but no output can satisfy its postcondition.",
  domain_satisfiable:
    "This assignment supplies a legal candidate input. Its output fields are irrelevant to this query.",
};
let selected = "absolute--drop-conjunct";
let probe = "extra_behavior";

function announce(message) {
  $("status").textContent = message;
}

function renderList() {
  const task = $("task-filter").value;
  const operator = $("operator-filter").value;
  const result = $("result-filter").value;
  const filtered = data.rows.filter(
    (row) =>
      (task === "all" || row.task === task) &&
      (operator === "all" || row.operator === operator) &&
      (result === "all" || row.classification === result),
  );
  $("result-count").textContent =
    `${filtered.length} of ${data.rows.length} contracts`;
  $("case-list").innerHTML = filtered.length
    ? filtered
        .map(
          (row) =>
            `<button type="button" data-case="${row.id}" aria-pressed="${row.id === selected}"><strong>${escape(row.title)}</strong><span>${escape(row.operator_label)} · ${row.classification === "changed" ? "Changed" : "Equivalent"}</span></button>`,
        )
        .join("")
    : "<p>No matching contracts. Reset the filters to see all 101.</p>";
  return filtered;
}

function copyBlock(source, label) {
  return `<div class="code-block"><pre>${escape(source)}</pre><button data-copy-code aria-label="Copy ${label}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V4H4v12h4"/></svg></button></div>`;
}

function formula(title, pre, post) {
  return `<section class="formula"><h4>${title}</h4><span class="caption">Legal inputs</span>${copyBlock(pre, title + " legal inputs")}<span class="caption">Permitted outputs</span>${copyBlock(post, title + " permitted outputs")}</section>`;
}

function renderDetail() {
  const row = rows.get(selected);
  if (!row) return;
  if (!row.checks[probe]) probe = "extra_behavior";
  const choices = Object.entries(probeNames)
    .map(
      ([key, name]) =>
        `<button data-probe="${key}" aria-pressed="${key === probe}"><span>${name}</span><small>${row.checks[key].status.toUpperCase()}</small></button>`,
    )
    .join("");
  const statuses = Object.entries(probeNames)
    .map(
      ([key, name]) =>
        `<p><span>${name}</span><strong>${row.checks[key].status.toUpperCase()}</strong></p>`,
    )
    .join("");
  $("detail").innerHTML =
    `<div class="detail-head"><div><span class="badge ${row.classification}">${row.classification === "changed" ? "Meaning changed" : "Equivalent"}</span><h3>${escape(row.title)} / ${escape(row.operator_label)}</h3><p>${escape(row.requirement)}</p></div><button id="copy-link">Copy case link</button></div><div class="formula-grid">${formula("Reference", row.reference_pre, row.reference_post)}${formula("Candidate", row.pre, row.post)}</div><div class="probe"><fieldset class="probe-picker"><legend>Inspect a check</legend>${choices}</fieldset><div id="probe-content"></div></div><details class="check-summary"><summary>All solver statuses for this contract</summary><div class="check-grid">${statuses}</div><p class="caption">Equivalence uses the four domain/behavior questions. Totality and domain satisfiability are auxiliary. UNKNOWN is unresolved.</p></details>`;
  renderProbe();
}

function renderProbe() {
  const row = rows.get(selected);
  const check = row.checks[probe];
  const names = [
    "domain_loss",
    "domain_gain",
    "outputless_input",
    "domain_satisfiable",
  ].includes(probe)
    ? row.inputs
    : [...row.inputs, ...row.outputs];
  let html;
  if (check.status === "sat") {
    html = `<p class="probe-message">${explanations[probe]}</p><div class="assignments">${names.map((name) => `<div class="assignment"><small>${row.inputs.includes(name) ? "Input" : "Output"}</small>${escape(name)} = ${check.witness[name]}</div>`).join("")}</div><div class="probe-status"><span class="badge ${probe === "domain_satisfiable" ? "unresolved" : "changed"}">SAT: assignment found</span><small>Saved solver model, checked by substitution. Domain/behavior witnesses also checked by the separate interpreter.</small></div>`;
  } else if (check.status === "unsat") {
    const text =
      probe === "outputless_input"
        ? "No legal input without an output exists in this encoding."
        : probe === "domain_satisfiable"
          ? "The candidate has no legal input."
          : "No distinguishing assignment exists for this particular check.";
    html = `<p class="probe-message">${text}</p><div class="probe-status"><span class="badge equivalent">UNSAT: no assignment</span><small>This resolves only the selected query. Read the other checks before drawing a broader conclusion.</small></div>`;
  } else {
    html =
      '<p class="probe-message">This query remains unresolved. The solver did not establish either a witness or its absence.</p><div class="probe-status"><span class="badge unresolved">UNKNOWN</span><small>The solver reported incomplete quantified reasoning (with a five-second per-query limit). This is not a totality or safety guarantee.</small></div>';
  }
  $("probe-content").innerHTML =
    html +
    `<p class="caption" style="margin-top:24px">Recorded query time: ${check.milliseconds.toFixed(3)} ms on the study machine. This page replays the result; it does not run Z3.</p>`;
}

function choose(id, updateHash = true) {
  if (!rows.has(id)) return;
  selected = id;
  const row = rows.get(id);
  probe =
    Object.keys(probeNames).find(
      (key) =>
        [
          "extra_behavior",
          "missing_behavior",
          "domain_loss",
          "domain_gain",
        ].includes(key) && row.checks[key].status === "sat",
    ) || "extra_behavior";
  if (updateHash) $("notice").hidden = true;
  if (updateHash)
    history.replaceState(null, "", `#case=${encodeURIComponent(id)}`);
  renderList();
  renderDetail();
  announce(`${row.title}, ${row.operator_label}: ${row.classification}.`);
}

function readHash() {
  const match = location.hash.match(/^#case=(.*)$/);
  if (!match) return;
  let id;
  try {
    id = decodeURIComponent(match[1]);
  } catch {
    id = "";
  }
  const valid = rows.has(id);
  $("notice").hidden = valid;
  $("notice").textContent = valid
    ? ""
    : "That case link is not in this saved run. Showing the absolute-value example.";
  for (const name of ["task-filter", "operator-filter", "result-filter"])
    $(name).value = "all";
  choose(valid ? id : "absolute--drop-conjunct", false);
  revealSection("explorer").scrollIntoView({ block: "start" });
}

document.addEventListener("click", async (event) => {
  const target = event.target.closest(
    "[data-case],[data-probe],[data-copy-code],#reset,#copy-link,#theme",
  );
  if (!target) return;
  if (target.dataset.probe) {
    probe = target.dataset.probe;
    document
      .querySelectorAll("[data-probe]")
      .forEach((button) =>
        button.setAttribute("aria-pressed", String(button === target)),
      );
    renderProbe();
    announce(
      `${probeNames[probe]}: ${rows.get(selected).checks[probe].status}.`,
    );
  }
  if (target.hasAttribute("data-copy-code")) {
    try {
      await navigator.clipboard.writeText(
        target.parentElement.querySelector("pre").textContent,
      );
      announce("Code copied.");
    } catch {
      announce("Copy failed. Select and copy the formula directly.");
    }
  }
  if (target.dataset.case) {
    choose(target.dataset.case);
    $("detail").focus();
  }
  if (target.id === "reset") {
    for (const name of ["task-filter", "operator-filter", "result-filter"])
      $(name).value = "all";
    $("notice").hidden = true;
    renderList();
    renderDetail();
    announce("Filters reset. All 101 contracts are available.");
  }
  if (target.id === "copy-link") {
    const url = new URL(location.href);
    url.hash = `case=${selected}`;
    try {
      await navigator.clipboard.writeText(url.href);
      announce("Case link copied.");
      target.textContent = "Link copied";
    } catch {
      announce("Copy failed. You can copy the address from your browser.");
    }
  }
  if (target.id === "theme") {
    const dark = document.documentElement.classList.toggle("dark");
    target.setAttribute(
      "aria-label",
      `Switch to ${dark ? "light" : "dark"} theme`,
    );
    try {
      localStorage.setItem("contract-theme", dark ? "dark" : "light");
    } catch {
      /* Theme still works without storage. */
    }
  }
});
document.addEventListener("change", (event) => {
  if (
    ["task-filter", "operator-filter", "result-filter"].includes(
      event.target.id,
    )
  ) {
    const filtered = renderList();
    if (filtered.length) {
      if (!filtered.some((row) => row.id === selected)) choose(filtered[0].id);
      else renderDetail();
    } else
      $("detail").innerHTML =
        "<h3>No matching contracts</h3><p>Reset the filters or choose a different task, mutation or result.</p>";
    announce(`${filtered.length} matching contracts.`);
  }
});
try {
  if (localStorage.getItem("contract-theme") === "dark")
    document.documentElement.classList.add("dark");
} catch {
  /* Default to light when storage is unavailable. */
}
$("theme").setAttribute(
  "aria-label",
  `Switch to ${document.documentElement.classList.contains("dark") ? "light" : "dark"} theme`,
);
window.addEventListener("hashchange", readHash);
renderList();
renderDetail();
readHash();

function adaptTextScale() {
  const large =
    Number.parseFloat(
      document.documentElement.style.getPropertyValue("--font-scale") || "1",
    ) > 1.3;
  document.documentElement.classList.toggle("large-type", large);
  if (large) document.querySelector(".chart-box details").open = true;
}
new MutationObserver(adaptTextScale).observe(document.documentElement, {
  attributes: true,
  attributeFilter: ["style"],
});
adaptTextScale();
