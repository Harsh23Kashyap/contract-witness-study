# A single correction does not establish a witness-assisted judging benefit

The registered primary model was unsupported and returned no valid decision. A prospectively amended primary returned five valid decisions before HTTP 429 stopped its sixth client invocation. Both primary comparisons are incomplete. Their conservative fixed-denominator scores are retained in the raw summary for accounting, not interpreted as model accuracy or an effect estimate. The local replication remains secondary.

All 459 planned local Qwen2.5-Coder 14B Q4_K_M judgments completed, with valid structured responses. Showing selected evidence corrected one decision relative to showing two ordinary valid executions, with no regressions. The balanced-accuracy difference is +0.55 percentage points, with a task-cluster bootstrap interval of 0.00 to +1.67 points. The interval includes zero; this small authored study does not establish a clear incremental benefit.

| Local evidence arm | Correct / 153 | Balanced accuracy | Equivalent correct / 62 | Changed correct / 91 | Wrong equivalence | Wrong change |
|---|---:|---:|---:|---:|---:|---:|
| Formulas only | 146 | 94.87% | 57 | 89 | 2 | 5 |
| Two valid reference executions | 146 | 94.61% | 56 | 90 | 1 | 6 |
| Selected evidence | 147 | 95.16% | 56 | 91 | 0 | 6 |

No local response was uncertain, invalid or missing. Selected evidence versus formulas alone fixes two decisions and loses one; its balanced-accuracy difference is +0.29 points, with interval −1.94 to +2.25 points. The equally informed four-query solver resolves all 153 encoded comparisons and supplies these labels. The model does not improve that oracle, and neither the oracle nor the model establishes that the manually written reference captures arbitrary English intent.

## What was tested

The frozen population contains all 101 preserved integer rows and 52 application rows, in 18 dataset-qualified task clusters: 62 equivalent and 91 changed comparisons. These fixtures were already inspected before registration. There is no unseen-task, official-test-split, natural-language-faithfulness or real-world error-rate claim.

Three arms show identical descriptions, variables, reference/candidate formulas and semantics. Formulas alone has no executions. Ordinary examples show two distinct valid reference executions selected independently of the candidate. Selected evidence shows a checked distinguishing execution and one valid execution for changed cases, and the same two valid executions for equivalent cases. Both example arms contain two assignments. Selection uses an oracle and extra preparation compute; this is not an equal-compute retrieval algorithm.

Cases, prompts, schema, source hashes, evidence and SHA-permuted call order were committed before inference. The statistical rule was locally registered: fixed 153-row denominators, paired base-task cluster percentile bootstrap, 5,000 resamples, seed 20261130. Analysis and validator code were committed during collection before outcomes were inspected. This is a local method registration, not external preregistration or a claim that every final analysis file predated inference.

## Two post-run illustrations

The one correction over ordinary examples is `integer:absolute--drop-conjunct`: a negative absolute-value output distinguishes the candidate from the nonnegative reference. It is an illustration selected after analysis, not a separately held-out demonstration.

Selected evidence still rejects six genuinely equivalent encoded edits: retry/drop-conjunct, clamp/drop-conjunct, saturating-increment/bump-constant, saturating-increment/tighten-boundary, sign/bump-constant and sign/drop-conjunct. For equivalent cases, the selected-evidence arm contains ordinary valid executions, not fabricated counterexamples. The inspector exposes all three recorded local verdicts and their explanations beside the saved global formal result. Explanations are model outputs, not verified reasoning.

## Computational cost

| Arm, 153 serial requests each | Reported input tokens | Reported output tokens | Client wall time |
|---|---:|---:|---:|
| Formulas only | 67,314 | 9,394 | 1,209.3 s |
| Two valid executions | 76,454 | 9,637 | 1,299.2 s |
| Selected evidence | 76,455 | 9,558 | 1,216.8 s |

Extracting and verifying previously saved oracle evidence took 0.188 s locally. This preparation timing excludes the original solver run. Token counts and raw model duration fields are retained. Request wall time includes client/runtime overhead; frontend development and browser checks ran concurrently on the same machine, so these are descriptive timings, not a controlled latency benchmark. Unreported costs of failed primary requests and internal CLI retries remain unknown. No subscription dollar cost or human review-time improvement is inferred.

## Preservation, independent checks and application

All 33 original sealed files remain byte-identical. Original findings, solver outputs and four auxiliary square-root implementability UNKNOWN results are preserved. All domain/behavior equivalence decisions resolved; auxiliary implementability is a separate question.

An independent implementation rechecks evidence truth, every response identity and parsed verdict, fixed-denominator metrics and paired cluster intervals. Deliberate bad-verdict, membership and summary corruptions are rejected. The public validator independently recomputes those measurements and reported costs from released scientific response fields. Original private hashes are retained as receipts, while public response hashes bind released fields. Local CLI diagnostics and installed-skill paths are omitted from public history and downloads; their omitted bytes cannot be rehashed from the public release.

The policy-change inspector lets a reader choose a saved edit, try exact integer executions, distinguish input-domain and permitted-output changes, reveal formal and recorded model results, save a personal decision, and export a cited JSON/Markdown review. It runs restricted arithmetic on fixed formulas, not a browser solver or live model. Personal notes and elapsed-open time never enter study metrics. Human usefulness, blinded review agreement and a genuinely new task cohort remain unrun.

Sources, runtime/model pins and attribution are in SOURCES.md; execution amendments and first failures remain separate. Implementation and analysis by Harsh Kashyap with Codex assistance. No affiliation, endorsement or outreach send is implied.
