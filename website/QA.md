# Browser QA record

28 November 2026. Browser-driven checks used the permitted Codex browser interface. No headless browser-control script was used for the manual checks. The local axe test page loads the built site and runs axe as a development harness; it is ignored and not deployed.

| Check | Observed result |
|---|---|
| Desktop 1440px | Header, three-line headline and exact witness board render; page width 1440px |
| Tablet 768px | No page overflow; stacked hero adopted after small diagram text was observed |
| Phone 390px | Single column, no page overflow |
| Phone at 200% text | Width remains 390px after fix; text/table alternatives replace fixed-coordinate diagrams |
| Light/dark | Visually inspected; theme-color transition contrast fixed |
| Filters | Maximum + input restriction gives 1 result; equivalent outcome then gives zero; Reset restores 101 |
| Narrowed-domain case | Legal reference input x=1,y=0 displayed as excluded; same postcondition retained |
| Equivalent case | Saturating increment / strict boundary gives no distinguishing assignment |
| Unknown check | Square-root totality shows incomplete quantified reasoning, not a successful proof |
| Keyboard | Enter activates Reset; skip link focuses selected-contract region |
| Copy link | Polite status confirms copy; selected case is encoded in the share URL |
| Local editor | Mobile action wrapping fixed; Cancel returns contenteditable=false; content controls restored |

The inherited edit infrastructure was checked as shipped; it is local editing, not a publication control. Fonts are locally served WOFF2 with retained licenses. Chart values have a semantic table alternative; formulas wrap. See ACCESSIBILITY_PERFORMANCE.md for separate axe, contrast, Lighthouse and unverified screen-reader/print coverage. Final publication checks and hosted report IDs are saved in results/site-publication.json and results/performance.json.

## Row containment regression check

Owner screenshot regression fixed: non-shrinking list buttons, readable secondary labels, and stacked comparisons at constrained widths. Checked 101 rows at 1440px/100%, 1440px/200%, and 390px/200%; zero overflowing rows, zero overlaps, no horizontal document overflow. At 768px/100%, the long Saturating increment task filter returned nine readable rows and the formula comparison stacked. These are browser layout checks; no new Lighthouse or screen-reader speech result is claimed for this CSS patch.

## Application redesign, 28 November 2026

Hosted commit 0f65eb4, deployment run 46062254533. PageSpeed: mobile 100, desktop 100; automated accessibility, best practices and SEO 100 on both. Mobile CLS 0; desktop CLS 0.008. Report: https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-contract-witness-study/0qdnwpberwfiw0pnjn4vdp. These are lab snapshots, with no field-user data.

Fresh light/dark axe checks report zero violations; remaining incomplete SVG contrast cases and manual limits are recorded in results/redesign-quality.json. Browser checks cover the new application controls, the original filters and data views, phone navigation, enlarged text, and editor restoration. Full-page screenshots include every section; representative state screenshots include application, explorer, findings/results and evidence. Browser clipboard contents were not independently confirmed, and actual VoiceOver speech remains unverified.

The first redesign performance report exposed a desktop CLS 0.269 regression. Reserving the guarantee SVG aspect ratio reduced it to 0.008 and restored the score from 87 to 100. Raw before/after reports remain in private proof files.
