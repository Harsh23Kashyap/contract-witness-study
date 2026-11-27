# Contract Witness UI review

28 November 2026, against UI-SPEC.md. Rendered desktop and phone; tablet and final live smoke checks recorded in QA.md. Screenshots remain in ignored website/qa.

| Pillar | Score | Evidence and remaining issue |
|---|---:|---|
| Copywriting | 3/4 | Hero states 7/65 with authored-suite scope visible; UNKNOWN and zero matches have explicit explanations. The four formal probes still need some prior logic knowledge. |
| Visuals | 3/4 | Concrete x=-1,r=-1 witness supplies the focal point; formula comparison and probe selection support inspection. Static hero illustrates a changed case while the headline concerns equivalent edits; selected-case section supplies the bridge. |
| Color | 3/4 | Named light/dark tokens; measured text and outline ratios; semantic words accompany color. Axe overlap checks require manual review, and editor palette choices are broader than the study palette. |
| Typography | 3/4 | Sora plus formula-only IBM Plex Mono, locally served. Formula text wraps at 200%; SVG labels switch to text/table alternatives. Dense contract details are less comfortable than the overview. |
| Spacing | 3/4 | Shared 8/16/24/32/48/64 rhythm; 390px gutters are an intentional 20px exception. The mobile case list adds a separate scroll area before the selected contract. |
| Experience | 3/4 | Native controls, status updates, empty/invalid states, deep links and no runtime data request. Main filter controls work; actual screen-reader speech and printed PDF remain unverified. |

Total: 18/24. This is a qualitative design review, not an accessibility or research-validity score.

Fixed blockers: enlarged summary overflow, nested landmark roles, theme-change foreground contrast. Replaced SVG stroke motion after a Lighthouse diagnostic; retained one short opacity entrance on the decorative brand mark. No stock illustration, generic AI diagram, decorative number badges, imitation typos or random code spacing added.

Sources reviewed: template.html, style.css, app.js, build.py, inherited local editor infrastructure. UI skill read snapshot recorded in skill-snapshot.json. Standalone Unslop unavailable; do not claim its execution.

## Contract-list overlap correction

28 November 2026, following the owner's screenshot. The earlier review missed a blocker: `.case-list` is a height-limited column flex container, and its buttons retained the default flex-shrink. With 101 items, buttons shrank while their two-line content overflowed into following rows. The prior automated accessibility score did not establish visual correctness.

Fixed `.case-list button` with `flex: 0 0 auto`, explicit wrapping and a zero minimum width. Preserved the scroll container and all mutation/result labels. Formula columns now use `minmax(0,1fr)`; at intermediate widths and enlarged text, reference/candidate and probe controls stack. Tablet section introductions stack and case badges keep their content width.

Rendered the explorer at 1440px, 768px and 390px, including 200% text on desktop and phone. Browser geometry checks found no overlapping buttons or rows with overflowing content; document width matched the viewport. Tested a long task label and filtered selection. Six-pillar review remains 18/24: this fixes a missed spacing/experience blocker rather than establishing a perfect interface. Scientific wording and result values are unchanged.

Cleanup: the change needs no explanatory scaffolding in the CSS or rewritten scientific claims. Clean Slop/Humanizer review found no additional filler to remove from the edited code/labels. Standalone Unslop was searched in installed Codex, Agents, Claude and shared skill folders and was unavailable; the UI critique was used instead, not represented as a standalone Unslop run.

## 28 November: application-lab redesign

Applied UI, Unslop, Clean Slop and Humanizer passes to the new work. Unslop credit: Damir Sokolovsky (@heydamir), https://github.com/heydamir/unslop, CC BY 4.0, source commit 620163eedb3529d9cd23a3994ed8d287d06f760d. Design decisions and official animation/accessibility references are in REDESIGN.md.

The visual audit used distinct identities, deliberate type hierarchy, quiet reading surfaces, real-data figures and finite SVG marker travel. Motion can be paused and follows reduced-motion preferences. Main text stays visible during animation. Small choices use visible buttons; the retrieval application adds a searchable native popover. No artificial writing errors, stock AI imagery or invented results were introduced.

Fresh browser checks covered phone navigation, desktop and phone application scenes, original explorer filters, empty search, six solver-check buttons, six application examples, retrieval entity inspection, metrics, confidence threshold endpoints, manual routing and frozen-rule reset. Search was retested after editor Cancel. Fixed the No-rule shortcut, missing mobile navigation, heading order, toolbar contrast, a 200%-text results-grid overflow and clipped mobile editor Cancel.

Axe-core 4.10.3 reports zero violations in light and dark modes (development harness suppresses CSS transitions to audit settled colors). Automated contrast still flags SVG/overlapping-chart cases for manual review; zero violations is not a claim of complete WCAG conformance or an actual spoken screen-reader audit. Geometry checks and browser accessibility trees supplement it. Full-page and key-state screenshots are kept locally outside Git in /tmp/professor-redesign-proof.

Copy pass: shortened the opening, connected each visual to an actual saved case, made exploratory and authored-policy limits explicit, and retained Codex assistance disclosure. Code pass: native browser animation, event delegation through editor restoration, shared motion controls, no animation dependency or unnecessary framework migration.

Hosted performance caught a real initial-layout regression: the guarantee SVG was inserted after the module loaded without reserving its height. Reserved its 520:330 aspect ratio before loading; the scene remains static in layout while markers animate. The first hosted report (desktop CLS 0.269) is retained as regression evidence, not presented as the final result.

Final hosted lab scores: 100 mobile / 100 desktop performance; 100 automated accessibility on both. See QA.md and results/redesign-quality.json for coverage and limits.

### Current six-pillar grade

| Pillar | Score | Evidence / remaining warning |
|---|---:|---|
| Copywriting | 3/4 | Concrete primary action and explicit study limits; the original evidence sections remain dense when expanded. |
| Visuals | 3/4 | Authored SVG scenes and actual-data comparisons establish hierarchy; small phone diagrams rely on adjacent HTML labels. |
| Color | 3/4 | Quiet paper surfaces and focused data accents; a few authored-scene colors remain local CSS constants rather than shared tokens. |
| Typography | 3/4 | Distinct display/body/technical roles and 200% text support; the inherited editor adds more sizes than the core reading scale. |
| Spacing | 3/4 | Repeated 8/16/24/32px rhythm; diagram coordinates and legacy editor spacing remain exceptions. |
| Experience | 3/4 | Search, empty states, real comparisons, native controls and editor restoration tested; actual speech-reader output and browser clipboard contents remain unverified. |

18/24 is a conservative whole-surface grade, not a performance or accessibility score. No task-blocking visual defect remains in the tested flows. The named warnings are retained rather than rounding the audit up to perfect. Tablet navigation was also brought under the wrapping layout through 900px.


## Shared editor repair, 28 November 2026

The main stylesheet now has an explicit `ui-page-styles` ID. Source editing, rollback and HTML extraction select that style instead of the first style injected into the head. Toolbar/editor SVGs keep their intrinsic widths inside minimum 44px controls. The source dialog header wraps at 390px and 200% text; Back remains reachable. A temporary outline was applied through Styles and removed by Cancel; application controls still responded afterward. Exact scoped evidence is in `results/editor-utility-audit.json`. This is a later utility check, not a new Lighthouse or spoken screen-reader result.

The phone hero also needed `min-width: 0` and text wrapping at 200%. The document now measures 390px wide in a 390px viewport, and the inventory gate still responds.
