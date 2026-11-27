# Contract Witness

An executable follow-up to [claimcheck](https://arxiv.org/abs/2610.17358v1): check whether a specification mutation changes its meaning, then inspect a concrete counterexample.

The study uses twelve authored mathematical-integer contracts. It does not rerun claimcheck's models or use the paper's benchmark rows. In the saved run, seven of 65 perturbation candidates remain equivalent; twelve narrowed-input candidates are distinguishable only when input domains are compared.

## Run locally

Install [uv](https://docs.astral.sh/uv/), then:

```sh
uv sync --frozen
uv run python scripts/run_study.py
uv run python scripts/validate.py
uv run python -m unittest discover -s tests -v
uv run python website/build.py
python3 -m http.server 8770 --directory website/dist
```

Open http://localhost:8770. The website replays saved results; it does not execute arbitrary contracts or call a model. Edit the named fixtures in scripts/contracts.py to run another local study. Expressions are parsed into a restricted AST, not evaluated as Python code.

Read [protocol](PROTOCOL.md), [findings](FINDINGS.md), [reading notes](NOTES.md), [sources](SOURCES.md) and [claim ledger](CLAIMS.md). Raw statuses, witnesses, runtimes, hashes and environment are in results/study.json. Validation covers saved witnesses and a separate bounded interpreter. Four auxiliary square-root totality checks remain unresolved; the explorer marks them explicitly.

## Scope

Z3 checks the formulas supplied, not whether English was formalized correctly. This is a small diagnostic fixture suite, not an estimate of real-world error rates. No upstream bug, model improvement, institutional affiliation or endorsement is claimed.

Implementation by Harsh Kashyap with Codex assistance. MIT licensed; font licenses retained in website/fonts. Research materials and source links are attributed in SOURCES.md. Private correspondence, résumé and application documents are excluded.

## Application lab

The hosted site now includes an interactive inventory gate and six application-policy fixtures. The extension evaluated 52 contracts: 33 changed, 19 equivalent, with 39 independently checked distinguishing assignments. Read [application findings](APPLICATION_FINDINGS.md) and [protocol](APPLICATION_PROTOCOL.md). Browser arithmetic is checked against 2,197 independently generated triples. This is a simplified policy study, not a production service.
