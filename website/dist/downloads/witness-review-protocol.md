# Witness-assisted policy review — prospective protocol

Registered locally on 30 November 2026, before any new judge inference. **UNRUN at registration.** Keep this file unchanged after registration; report execution and amendments separately.

## Question and scope

Does a concrete distinguishing execution help a fixed model judge compare a candidate contract with an explicit reference, beyond showing ordinary valid executions? This is an evidence-handoff experiment on existing authored integer fixtures. It is not natural-language faithfulness evaluation, claimcheck reproduction, an unseen-task benchmark, human review, or a new solver algorithm. The reference's correspondence to English remains an assumption. The exact solver oracle already decides the encoded question.

## Population and evidence

Use every row of the preserved `results/study.json` and `results/applications.json`: 101 integer rows and 52 application rows, 153 total, grouped into 18 base tasks with dataset-qualified keys. Do not select rows by model outcomes. Keep all 62 equivalent and 91 changed classifications, including trivial controls and redundant perturbations; disclose their composition. Four original auxiliary totality UNKNOWN checks remain separate from the resolved domain/behavior decisions. This suite was inspected before protocol writing; there is no train/test split or generalization claim.

Generate two distinct valid reference executions per base task by deterministic integer enumeration in increasing absolute magnitude, with variable names in their declared order. Try values 0, 1, -1, 2, -2 through 16, -16. Retain the first two complete assignments satisfying the reference precondition and postcondition. If fewer than two are found, record the failure and stop before judge calls; do not silently swap cases.

For changed cases choose the first independently validated saved assignment in fixed probe order: domain_loss, domain_gain, extra_behavior, missing_behavior. Complete all declared input/output variables; domain-only assignments already include them in the saved solver model. Equivalent cases receive no fabricated counterexample. Verify every evidence assignment with a separate expression interpreter before inference.

## Three matched arms

All arms show the identical English description, variables, reference pre/postcondition, candidate pre/postcondition, decision vocabulary and formal semantics. Do not show task/operator titles, row IDs, dataset labels, gold classification, solver SAT/UNSAT results or an upstream verdict. Use mathematical integers, explicit Boolean operators, and the same instruction to compare both legal inputs and allowed behavior.

1. **Formulas:** no execution examples.
2. **Valid examples:** the two valid reference executions, selected without consulting the candidate.
3. **Selected evidence:** a saved distinguishing assignment plus the first valid reference execution for changed rows; the same two valid executions for equivalent rows. Remove duplicate assignments and fill from the second valid execution when needed so both evidence arms always show two distinct assignments.

Execution blocks use the same neutral heading and contain values only. They do not state which side accepts or which selection procedure supplied them. The selection procedure itself uses the solver oracle and is not an equal-compute retrieval method; its generation/verification cost is recorded. Absence of an observed discrepancy never proves equivalence. Both example arms have the same number of assignments, while actual token lengths may differ and will be reported.

## Judges, inference and freezing

Primary: installed authenticated Codex CLI 0.153.0, explicitly requested model `gpt-6.1-sol`, medium reasoning effort, fresh ephemeral session per row/arm, strict structured final response. Record the actual served model identifier if exposed; hosted weights are opaque and not hash-pinnable. Disable shell, web search, apps, plugins, memory, browser/computer use, hooks and multi-agent tools; use an empty research scratch directory, ignore user configuration, and suppress project documentation. Record invocation and events. Any tool invocation invalidates that request, remains in the record, and is not silently retried. If a capability cannot be isolated, stop this provider with an explicit feasibility report.

Secondary replication: local Ollama 0.17.4, `qwen2.5-coder:14b-instruct`, manifest digest `9ec8897f747e246e970bc5cfdda85d22f1123dc2e3d34978a010a75968716849`, Q4_K_M, 14.8B. Use stateless `/api/chat`, no tools, stream=false, JSON-schema output, temperature=0, seed=20261130, num_ctx=8192, num_predict=256. Pin the model template/metadata as well as the digest. This quantized local replication cannot replace a failed or incomplete primary run.

Freeze source code, prompt text, schema, source hashes, evidence inputs and call order in Git before first inference. Call order is a SHA-256 permutation over dataset-qualified row key, arm and fixed seed 20261130. Each judge gets one response per row/arm; no prompt tuning, best-of sampling or outcome-based reruns. Providers may run independently, but requests within a provider are serial. Save raw events/responses and timing before parsing or aggregation.

Judge outputs: verdict `equivalent`, `changed` or `uncertain`, plus a short explanation. Judge explanations are outputs to inspect, not verified reasoning. A valid verdict must parse from the final JSON and use the exact vocabulary. Timeout, invalid JSON, missing final response, tool use or quota failure is recorded. Stop a provider on service/auth/quota failure, preserve partial results and do not restart it automatically. Do not claim a complete primary experiment from a secondary result.

## Analysis and decision rule

Primary comparison: selected evidence minus valid examples for balanced accuracy, the mean of equivalent and changed recall. Uncertain, invalid and missing decisions count as incorrect in the fixed 153-row intention-to-evaluate denominator; report completion and valid-response coverage separately. If any primary request is missing because the provider stopped, the planned primary comparison is incomplete and cannot meet the favorable-result criterion, regardless of a computed conservative score.

Report a paired base-task cluster bootstrap 95% percentile interval over 5,000 resamples, seed 20261130: resample all 18 task clusters with replacement, preserving all their variants and paired conditions. Favorable primary evidence requires complete primary execution and a lower interval bound above zero. Otherwise report a tie, uncertain comparison, negative result or feasibility stop as warranted. Cluster uncertainty remains conditional on this small authored task mix and does not address shared cross-task templates, reference errors or pretraining exposure.

Separately report wrong-equivalence decisions on the 91 changed cases, wrong-change decisions on the 62 equivalent cases, uncertain/invalid/missing counts, paired fixes/regressions/ties, accuracy, and all three arms per judge. Do not hide a changed/equivalent tradeoff in the average. Comparisons to formulas-only, between judges, and subgroup analyses are descriptive secondary results with unadjusted intervals. Show the exact four-query solver oracle as an equally informed formal control; it is the gold procedure here, not a method the LLM can outperform on these labels.

Record model input/output tokens, local evidence-generation/verification time, request wall time, model-reported duration when available, and failed-call costs. Do not invent dollar costs for subscription usage. Model tokens and latency are computational cost, not human review effort. Human review time, agreement and usability remain **UNRUN**; the application may retain local per-review elapsed time only as personal workflow metadata, excluded from this experiment.

## Preservation and validation

Validate original-file hashes before/after execution. Never overwrite original result files or seals. Use append-only attempt directories, per-request raw records and a run manifest. Preserve first failures and amend explicitly before a different implementation attempt. Independently recompute population counts, evidence truth, labels/metrics, call coverage and paired intervals without importing the scoring implementation. Deliberate bad-verdict, wrong-assignment and membership corruptions must be rejected. No email, issue, PR or outreach message is sent as part of this experiment.
