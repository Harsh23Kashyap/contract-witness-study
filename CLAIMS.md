# Claim ledger

| Claim | Evidence | Boundary |
|---|---|---|
| 12 tasks, 101 evaluated, 7 skipped | results/study.json + results/validation.json | Authored integer fixtures, not paper data |
| 7 of 65 mutation candidates preserve meaning | operator counts in results/study.json | Chosen operators and fixture mix only |
| 12 domain-only changes | four probe statuses on restrict-input rows | Shared-domain-postcondition baseline ablation |
| 58 changed rows have witnesses | results/validation.json, scripts/validate.py | Formula interpretation, not a natural-language oracle |
| 4 auxiliary totality checks unresolved | raw checks, study summary | Never labelled equivalent as a totality conclusion |
