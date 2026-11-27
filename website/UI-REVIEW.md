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
