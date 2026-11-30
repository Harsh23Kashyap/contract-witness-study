import { motionControls } from "./motion.js?v=dae642995535";
import { inventoryPolicy } from "./application-model.mjs?v=5bff6e3f1d1f";

const payload = JSON.parse(
  document.getElementById("application-data").textContent,
);
const $ = (id) => document.getElementById(id);
const escape = (value) =>
  String(value).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const motion = motionControls();
let heroMode = "extra",
  policy = "missing-update",
  stock = 8,
  application = "inventory";

function heroScene(mode) {
  const points = [];
  for (let x = -3; x <= 3; x++)
    for (let y = -3; y <= 3; y++) {
      const reference = mode === "domain" || y === Math.abs(x);
      const candidate =
        mode === "domain"
          ? x === 0
          : mode === "same"
            ? reference
            : y === x || y === -x;
      const kind =
        candidate && reference
          ? "point-shared"
          : candidate
            ? "point-extra"
            : reference
              ? "point-missing"
              : "point-unused";
      points.push(
        `<circle cx="${260 + x * 44}" cy="${180 - y * 34}" r="${reference || candidate ? 7 : 2}" class="${kind}"><title>x=${x}, ${mode === "domain" ? "y" : "r"}=${y}: reference ${reference ? "permits" : "rejects"}, candidate ${candidate ? "permits" : "rejects"}</title></circle>`,
      );
    }
  const witness = mode === "domain" ? { x: 1, y: 0 } : { x: -1, y: -1 };
  const ring =
    mode === "same"
      ? ""
      : `<circle cx="${260 + witness.x * 44}" cy="${180 - witness.y * 34}" r="16" class="witness-ring"/><path d="M${280 + witness.x * 44} ${180 - witness.y * 34}h55" class="witness-guide"/>`;
  return `<svg class="diagram-svg guarantee-map" viewBox="0 0 520 330" role="img" aria-label="Finite integer slice comparing the reference and candidate. Highlighted point is a saved witness where one exists."><defs><pattern id="guarantee-grid" width="44" height="34" patternUnits="userSpaceOnUse"><path d="M44 0H0V34" fill="none" stroke="currentColor" opacity=".1"/></pattern></defs><rect x="68" y="32" width="384" height="266" rx="16" fill="url(#guarantee-grid)"/><path d="M86 180h348M260 48v240" class="axis"/>${points.join("")}${ring}<circle cx="86" cy="180" r="5" class="scan-marker" data-travel="348,0"/><text x="420" y="205" fill="currentColor">x</text><text x="274" y="52" fill="currentColor">${mode === "domain" ? "y" : "r"}</text><text x="116" y="317" fill="currentColor">−3</text><text x="255" y="317" fill="currentColor">0</text><text x="390" y="317" fill="currentColor">3</text></svg>`;
}

function renderHero() {
  const copy = {
    extra: {
      title: "A negative absolute value",
      text: "x = −1, r = −1. The edit permits it; the reference does not.",
      id: "absolute--drop-conjunct",
      status: "Extra permitted output",
    },
    same: {
      title: "Different syntax, same guarantee",
      text: "Double negation changes the expression, not the allowed integer pairs.",
      id: "absolute--double-negation",
      status: "No distinguishing assignment",
    },
    domain: {
      title: "A smaller legal input domain",
      text: "x = 1, y = 0 is a legal maximum input, but x == 0 excludes it.",
      id: "maximum--restrict-input",
      status: "Lost legal input",
    },
  }[heroMode];
  $("guarantee-stage").innerHTML = heroScene(heroMode);
  $("guarantee-title").textContent = copy.title;
  $("guarantee-explanation").textContent = copy.text;
  $("guarantee-status").textContent = copy.status;
  $("guarantee-open").href = `#case=${copy.id}`;
  document
    .querySelectorAll("[data-hero-mode]")
    .forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.heroMode === heroMode)),
    );
}

function cubes(count, startX, startY, kind) {
  return Array.from({ length: Math.max(0, count) }, (_, i) => {
    const x = startX + (i % 4) * 38,
      y = startY + Math.floor(i / 4) * 42;
    return `<g class="cube ${kind}"><path class="cube-top" d="M${x} ${y}l17-9 17 9-17 10Z"/><path class="cube-left" d="M${x} ${y}l17 10v22l-17-10Z"/><path class="cube-right" d="M${x + 17} ${y + 10}l17-10v22l-17 10Z"/></g>`;
  }).join("");
}

function renderInventory() {
  const request = Number($("request-units").value),
    remaining = Number($("remaining-units").value);
  const result = inventoryPolicy(stock, request, remaining, policy);
  $("stock-value").value = stock;
  $("request-value").value = request;
  $("remaining-value").value = remaining;
  document
    .querySelectorAll("[data-stock-step]")
    .forEach(
      (b) =>
        (b.disabled =
          Number(b.dataset.stockStep) < 0 ? stock === 0 : stock === 12),
    );
  const status =
    result.reference === result.candidate
      ? result.reference
        ? "Both contracts accept"
        : "Both contracts reject"
      : result.candidate
        ? "The edited contract admits the wrong state"
        : "The edit excludes a valid request";
  $("inventory-verdict").innerHTML =
    `<div class="verdict-item"><span>Reference</span><strong class="${result.reference ? "verdict-pass" : "verdict-fail"}">${result.reference ? "Accept" : "Reject"}</strong></div><div class="verdict-item"><span>Edited contract</span><strong class="${result.candidate ? "verdict-pass" : "verdict-fail"}">${result.candidate ? "Accept" : "Reject"}</strong></div><p>${status}</p>`;
  $("candidate-rule").textContent =
    policy === "missing-update"
      ? "remaining >= 0"
      : policy === "restricted-input"
        ? "stock == 0 and remaining == stock − request"
        : "remaining == stock − request and remaining >= 0";
  $("inventory-scene").innerHTML =
    `<svg class="diagram-svg warehouse-svg" viewBox="0 0 660 300" role="img" aria-label="Inventory policy diagram: starting stock ${stock}, requested ${request}, reported remaining ${remaining}, expected ${result.expected}. ${status}."><path class="warehouse-floor" d="M20 236 160 165l155 78-144 49Z"/><path class="warehouse-floor" d="M390 236 530 165l112 56-140 71Z"/><path class="shelf-line" d="M34 234h210M402 234h210"/>${cubes(stock, 54, 112, "stock-unit")}${cubes(remaining, 422, 112, result.candidate && !result.reference ? "disputed-unit" : "stock-unit")}<rect x="270" y="84" width="104" height="152" rx="18" class="policy-gate"/><path d="M290 116h64M290 136h46M290 156h58" class="gate-lines"/><path d="m298 200 14 14 24-30" class="gate-check"/><path d="M220 178h48M376 178h40" class="flow-line"/><circle cx="222" cy="178" r="6" class="parcel" data-travel="190,0"/><circle cx="222" cy="178" r="4" class="parcel" data-travel="190,0"/><text x="56" y="40" fill="currentColor">${stock} in stock</text><text x="276" y="40" fill="currentColor">${request} requested</text><text x="424" y="40" fill="currentColor">${remaining} reported left</text><text x="58" y="282" fill="currentColor">Input inventory</text><text x="418" y="282" fill="currentColor">Expected: ${result.expected}</text></svg>`;
}

function renderApplication() {
  const group = payload.rows.filter((row) => row.task === application);
  const row =
    group.find(
      (r) => r.operator === "drop-conjunct" && r.classification === "changed",
    ) || group.find((r) => r.classification === "changed");
  const checkName = [
    "extra_behavior",
    "domain_loss",
    "missing_behavior",
    "domain_gain",
  ].find((k) => row.checks[k].status === "sat");
  const check = row.checks[checkName];
  $("application-detail").innerHTML =
    `<span class="lab-kicker">A saved application counterexample</span><h3>${escape(row.title)}</h3><p>${escape(row.requirement)}</p><div class="witness-values">${Object.entries(
      check.witness,
    )
      .map(
        ([k, v]) =>
          `<span><small>${escape(k)}</small><strong>${v}</strong></span>`,
      )
      .join(
        "",
      )}</div><p class="caption">${escape(row.operator_label)} / ${checkName.replaceAll("_", " ")}. Independently checked saved assignment.</p><details><summary>Inspect the candidate formula</summary><div class="code-block"><pre>${escape(row.pre)}\n${escape(row.post)}</pre><button data-copy-code aria-label="Copy application contract">Copy</button></div></details>`;
  document
    .querySelectorAll("[data-application]")
    .forEach((b) =>
      b.setAttribute(
        "aria-pressed",
        String(b.dataset.application === application),
      ),
    );
}

document.addEventListener("click", (event) => {
  const hero = event.target.closest("[data-hero-mode]");
  if (hero) {
    heroMode = hero.dataset.heroMode;
    renderHero();
    if (event.detail) motion.replay($("guarantee-stage"));
  }
  const mode = event.target.closest("[data-policy]");
  if (mode) {
    policy = mode.dataset.policy;
    document
      .querySelectorAll("[data-policy]")
      .forEach((b) => b.setAttribute("aria-pressed", String(b === mode)));
    renderInventory();
    if (event.detail) motion.replay($("inventory-scene"));
  }
  const step = event.target.closest("[data-stock-step]");
  if (step) {
    stock = Math.min(12, Math.max(0, stock + Number(step.dataset.stockStep)));
    renderInventory();
  }
  if (event.target.closest("#use-correct-stock")) {
    $("remaining-units").value = Math.max(
      0,
      stock - Number($("request-units").value),
    );
    renderInventory();
  }
  const app = event.target.closest("[data-application]");
  if (app) {
    application = app.dataset.application;
    renderApplication();
  }
});
document.addEventListener("input", (event) => {
  if (["request-units", "remaining-units"].includes(event.target.id))
    renderInventory();
});
renderHero();
renderInventory();
renderApplication();

document.addEventListener("ui-content-restored", () => {
  renderHero();
  renderInventory();
  renderApplication();
});
