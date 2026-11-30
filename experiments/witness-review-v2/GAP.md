# From a demonstration to a review decision

30 November 2026. Baseline `7c170e4ec4de1d0f3c287585ebd02021a3c543aa`, clean on inspection. Original results and seals remain authoritative. This document proposes an upgrade; it reports no new model result.

## Scientific gap

The original 101 integer cases and 52 application cases establish relations between manually authored formulas. They do not establish whether a downstream judge uses the exported evidence correctly. A solver already decides the encoded equivalence question. Adding an LLM does not improve that oracle; a useful follow-up measures reliability of the handoff from formal evidence to a review decision.

The baseline has not compared witness-assisted judging with the same judge given the same reference/candidate formulas, or with ordinary valid executions. A witness might reduce missed changes, add no benefit, or cause overconfident rejection of equivalent edits. All three outcomes matter. The corpus is an existing, inspected authored suite, not new real-world or held-out benchmark data. Task variants are dependent; uncertainty must respect their base-task groups.

Current primary sources were checked: claimcheck remains arXiv v1; its repository HEAD is still `8eb37fedc0acb5bc5f89efc3933cb3955268a4bd`. Section 6 explicitly discusses reference-equivalence checks and systems using distinguishing traces. This upgrade cannot claim novelty for either idea. It is a matched evidence-presentation experiment and a review-tool integration, rather than a reproduction of claimcheck's natural-language faithfulness benchmark. Focused rereading of Sections 6–7 complements the baseline's recorded full-paper reading; no new full-repository audit is claimed.

## Application gap and direction

Native inspection confirmed that the current inventory simulator applies the correct count and changes both contracts to Accept. Its gate visualization and distinct cool-slate design already work. Replacing them with another visual treatment would add little. The missing task is a policy-change review: select a proposed change, inspect its formula difference and executions, make a decision, and export a portable, cited review packet.

Build a pull-request-style inspector with a semantic difference ledger: legal inputs on one axis, permitted outputs on the other, tied to an exact distinguishing assignment and two valid reference executions. The visual should explain what changed, including equivalent edits and unresolved auxiliary checks. Save personal decisions separately from study classifications. A reviewer can request more evidence instead of approving automatically. Export Markdown and JSON with source hashes, formulas, cited assignments, decision and note. The application replays evidence; it does not run an arbitrary solver, a production policy engine, or a model in the browser.

Keep Sora, formula-only mono, existing slate tokens, the inventory gate and the original explorer. The new signature is the trace of a proposed formula edit through domain and behavior checks, rather than the Jure rank correspondence design. Finite, user-started stepping should move an assignment through the comparison and stop; static text/table alternatives remain available.

## Baseline audit and reading scope

Read findings, both protocols, claim ledger, notes, sources, next-experiment proposal, design contract/review, QA record, worked record and the original solver/application implementations. `QUALITY.md` is absent; dated quality evidence is in `website/QA.md`, `website/UI-REVIEW.md` and saved results. Some inherited UI-review prose refers to retrieval controls from another project, so it is not adequate evidence for this upgrade. Fresh project-specific receipts are required.

Baseline screenshots: `qa/baseline-hero.png` and `qa/baseline-inventory-corrected.png` beside this experiment. These are observed baseline states, not a new full accessibility audit. The actual spoken-reader and clipboard gaps remain open.

The selected skill stack is UI, Unslop, Clean Slop, Humanizer and prompt guidance. Existing approved scope and the handoff authorize routine design choices without another approval round. Unslop attribution: Damir Sokolovsky (@heydamir), https://github.com/heydamir/unslop, CC BY 4.0, revision `620163eedb3529d9cd23a3994ed8d287d06f760d`.
