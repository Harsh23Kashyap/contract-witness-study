# Proposed next experiment

Exploratory proposal, chosen after inspecting this run; not executed.

Question: when an LLM judge is asked whether a formalization matches a requirement, does a distinguishing assignment improve its decisions without harming acceptance of equivalent rewrites?

Prerequisites: real benchmark artifacts with known reference formalizations, appropriate licenses, access to exact model versions and an agreed budget. This study's authored fixtures are suitable for tool regression tests, not enough to establish model performance.

Design: hold out base tasks before mutation, so variants of a task stay in one split. Compare matched-information single-call judging, blind round-trip judging and each with a witness. Include equivalent edits and defects of several strengths; do not show mutation-bearing row identifiers. A witness for non-equivalence to a reference is useful evidence, but it does not by itself prove that the candidate is less faithful to natural language. Adjudicate reference quality and direction separately.

Freeze prompts, model revisions, temperature, solver limits, scoring and sample selection before evaluation. Use paired decisions; report faithful/disputed recall separately and base-task-clustered uncertainty. Include cost, unknown solver results and judge disagreement. Never replace a missing proof with an assumed mutation label.

A small first contribution could be a witness-export adapter and regression cases for existing benchmark curation. No issue or pull request has been posted to the upstream project by creating this proposal.
