# Accessibility and performance checks

28 November 2026. Local browser checks and hosted PageSpeed Insights report; these are distinct from a full screen-reader test.

## Verified behavior

- Task, mutation and result filters; the zero-match state; reset to 101 contracts.
- Domain-only maximum case shows a lost legal input and unchanged shared-domain output checks.
- Equivalent saturating-increment case shows UNSAT, not a fabricated witness.
- Square-root auxiliary totality query shows UNKNOWN and the solver's incomplete-quantifier limitation.
- Shareable case selection, invalid-link fallback, source formulas, visible status announcements.
- 390px layout and 200% text: summary overflow fixed; formulas wrap; enlarged diagrams have readable text/table alternatives.
- Light/dark themes. Theme transitions no longer animate foreground colors against an instantly changed background.
- Semantic landmarks corrected after axe flagged nested banner/complementary roles. Page tools have a named region.

Automated axe-core 4.10.3: no reported violations on the corrected light or dark default explorer. The local harness left 126 color checks incomplete because of overlapping backgrounds; this is not an automatic contrast pass. Token-pair calculations in results/contrast.json show body/secondary text above 6:1 and input outlines above 3:1 in both themes. Hosted Lighthouse also reports accessibility 100. Dynamic states and keyboard checks remain separate evidence.

## Hosted lab measurement

[PageSpeed report](https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-contract-witness-study/kj13am899kg3ndl6e1eiyn?form_factor=mobile), captured 28 November 2026 at 00:24 IST, Lighthouse 13.6.0, Chromium 157.0.8103.38.

| Metric | Mobile (Moto G Power / slow 4G) | Desktop |
|---|---:|---:|
| Performance | 100 | 100 |
| Accessibility | 100 | 100 |
| Best practices | 100 | 100 |
| SEO | 100 | 100 |
| FCP | 1.0 s | 0.3 s |
| LCP | 1.0 s | 0.3 s |
| Total blocking time | 0 ms | 0 ms |
| Cumulative layout shift | 0 | 0.007 |
| Speed index | 2.5 s | 0.5 s |

No field/real-user dataset was available. Scores are single lab measurements and may vary. An initial report flagged non-composited SVG stroke motion. A later mobile check also caught CLS 0.216 and performance 89. The witness panel was made stationary and only the display font remains preloaded; the final measurement above has CLS 0 and no animation diagnostic. The decorative brand mark retains a short opacity entrance. The regression evidence is retained in results/performance-regression.json. The host cache-lifetime suggestion concerns about 44 KiB of local fonts; GitHub Pages controls response cache headers. Font assets are locally subset and licensed. No framework or chart dependency is downloaded at runtime.

## Remaining coverage

The accessibility tree, semantic controls, live-region content and keyboard paths were inspected. VoiceOver/NVDA/JAWS speech and rotor output were not verified in this browser environment, and no screen-reader certification is claimed. Print styles expand methods and keep dark-theme colors readable on paper; an exported PDF has not been inspected. Reduced-motion stylesheet disables animation; OS/browser preference behavior is not a substitute for a full device matrix.

UI Skills 0.2.4 guidance was loaded with npx: wshobson/screen-reader-testing and ibelick/fixing-motion-performance. The standalone Unslop skill was unavailable at the former path; the current UI skill's slop critique was used instead and is not represented as a standalone Unslop run.
