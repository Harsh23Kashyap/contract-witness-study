# Contract Witness

[Original study website](https://harsh23kashyap.github.io/contract-witness-study/) · [Interactive review](https://harsh23kashyap.github.io/contract-witness-study/upgraded/)

An executable follow-up to [claimcheck](https://arxiv.org/abs/2610.17358v1): check whether a specification mutation changes its meaning, then inspect a concrete counterexample.

The study uses twelve authored mathematical-integer contracts. It does not rerun claimcheck's models or use the paper's benchmark rows. In the saved run, seven of 65 perturbation candidates remain equivalent; twelve narrowed-input candidates are distinguishable only when input domains are compared.

## Run locally

Install [uv](https://docs.astral.sh/uv/), then:


For the commands below, first use the isolated research checkout described in the [reproduction guide](presentation/REPRODUCING.md). This branch also contains maintained website and publishing changes.

```sh
uv sync --frozen
uv run python scripts/validate.py
uv run python -m unittest discover -s tests -v
uv run python website/build.py
uv run python website/verify_review.py
node --test website/application-model.test.mjs website/review-model.test.mjs
python3 -m http.server 8770 --directory website/dist
```

Open http://localhost:8770. The website replays saved results; it does not execute arbitrary contracts or call a model. Edit the named fixtures in scripts/contracts.py to run another local study. Expressions are parsed into a restricted AST, not evaluated as Python code.

Read [protocol](PROTOCOL.md), [findings](FINDINGS.md), [reading notes](NOTES.md), [sources](SOURCES.md) and [claim ledger](CLAIMS.md). Raw statuses, witnesses, runtimes, hashes and environment are in results/study.json. Validation covers saved witnesses and a separate bounded interpreter. Four auxiliary square-root totality checks remain unresolved; the explorer marks them explicitly.

## Scope

Z3 checks the formulas supplied, not whether English was formalized correctly. This is a small diagnostic fixture suite, not an estimate of real-world error rates. No upstream bug, model improvement, institutional affiliation or endorsement is claimed.

Implementation by Harsh Kashyap. MIT licensed; font licenses retained in website/fonts. Research materials and source links are attributed in SOURCES.md. Private correspondence, résumé and application documents are excluded.

## Application lab

The hosted site now includes an interactive inventory gate and six application-policy fixtures. The extension evaluated 52 contracts: 33 changed, 19 equivalent, with 39 independently checked distinguishing assignments. Read [application findings](APPLICATION_FINDINGS.md) and [protocol](APPLICATION_PROTOCOL.md). Browser arithmetic is checked against 2,197 independently generated triples. This is a simplified policy study, not a production service.

## Policy-change review inspector

Choose among all 153 preserved comparisons, inspect both formulas, and try a complete input/output assignment. The browser evaluates these fixed formulas with exact `BigInt` arithmetic through a restricted AST. It neither runs an SMT solver nor proves equivalence by sampling. Two valid reference executions and a saved distinguishing assignment are available where applicable; the global result remains the original solver result.

Record a personal review decision and note, then export JSON or Markdown with the exact execution, original formulas and source/case hashes. Notes stay in the browser. Malformed or stale notes are preserved while a new session uses memory only. Reviews never enter scientific scores and do not approve production policies. Elapsed-open time includes idle time and other cases; human review utility is unmeasured.

## Separately registered witness-assisted judge check

The [v2 protocol](experiments/witness-review-v2/PROTOCOL.md) freezes 153 already inspected authored fixtures, three matched evidence arms and 459 planned decisions per model. The registered primary model was unsupported. A [prospectively amended primary](experiments/witness-review-v2/AMENDMENTS.md) returned five valid decisions before a quota error stopped it. Both remain incomplete; the local Qwen replication is secondary. Execution state and eventual results are reported separately from the original solver study. This is a local method registration, not external preregistration or a new solver algorithm.

The released analysis can be checked without making model calls:

```sh
uv run python experiments/witness-review-v2/validate_inputs.py
uv run python experiments/witness-review-v2/validate_public.py
```

`public-audit.json` contains scientific prompts/responses, usage, decisions and terminal states. Public hashes bind those released fields. Private CLI commands, stdout/stderr and the installed-skill inventory are omitted; their original hashes are provenance receipts, not a way to reconstruct omitted bytes. The full private audit was checked before export. The amended execution snapshot is preserved privately rather than included in public Git history; the original inputs and local inference client retain their pre-inference commits.

Reproducing inference is optional, requires the pinned runtime/model and must use a new copy of this project with fresh attempt directories. `run.py local` makes local model calls; `run.py primary` and `run_primary_amended.py` require a supported authenticated CLI. Never append to the preserved attempts or substitute a new judge into this report. To prepare the amended client's machine-specific context, run `make_context.py` with every installed skill root as an argument. It writes a new ignored file and does not run inference. Inspect actual CLI isolation warnings and stop on any feasibility failure. No credentials or user defaults are changed by the scripts.

The ordinary website build and CI validate saved evidence; they do not regenerate model responses. To investigate a different original fixture, work in a separate copy before invoking `scripts/run_study.py`; preserve the published results and seals.
