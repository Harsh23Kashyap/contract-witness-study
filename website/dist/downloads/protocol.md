# Specification mutation audit protocol

Frozen before evaluation, 28 November 2026.

Question: on a small, authored collection of integer contracts, which mutation operators actually change the set of permitted input/output pairs? Can a concrete witness explain the difference?

This is an independent solver-backed follow-up to claimcheck, not a reproduction of its model results or an evaluation on its released benchmark. No model is queried. References are manually formalized mathematical requirements; their correspondence to English is an assumption, not a theorem established by the solver.

Population: twelve named integer-contract tasks declared in `scripts/contracts.py`. Use every task and every applicable mutation. No sampling and no held-out test split: this is a diagnostic fixture suite, not a learned detector benchmark. No method selection based on evaluated labels.

Operators: original, conjunction with True, double negation (three expected-equivalent arms including the original); drop one conjunct, change the first numeral by +1, tighten the first non-equality boundary, negate the postcondition, restrict the first input to zero, and replace the postcondition with True. Inapplicable operators are recorded as skipped with a reason, not silently replaced. Mutate formulas structurally, not by string replacement. Check both the input domain and the permitted behavior.

Formalization: unbounded mathematical integers. For each reference `(P,Q)` and candidate `(P',Q')`, check: domain loss `P and not P'`; domain gain `P' and not P`; extra behaviors `P and P' and Q' and not Q`; missing behaviors `P and P' and Q and not Q'`. Also check that each precondition is satisfiable and that no legal input lacks an output, using an existential input / universal output query. A candidate with lost inputs is not accepted just because its outputs agree on the remaining inputs. Timeouts and unknown are unresolved, never equivalent.

Decision: changed if any domain/behavior query is SAT; equivalent only if all four are UNSAT; unresolved otherwise. Store every solver status and SAT model. Confirm each saved witness satisfies its query by substitution. A separate bounded enumerator over [-2,2] checks classifications independently where a witness is in range; lack of a bounded witness is not a proof.

Primary outputs: classification by operator; count of mutation candidates that remain equivalent; witness coverage; input-domain defects missed by checking shared-domain postconditions alone. Do not report detection accuracy against operator-intended labels as if those labels were a semantic oracle. Do not claim model performance, a discovered upstream bug, or generalization beyond these fixtures.

Environment: Python 3.12+, pinned z3-solver. Fixed task/operator order. Solver timeout 5 seconds per query; no random sampling. Save versions, source hashes, per-query runtime, raw models, formulas and summary. Re-run tests, independently recompute summary, and inspect representative equivalent, weakened, strengthened and narrowed-domain cases.

Limits: manually authored references, small synthetic suite, no real-world frequency estimate, no Dafny/Lean execution, no heap/arrays/floating point, no automated natural-language formalization. Z3 proofs here establish only properties of the encoded formulas. The paper's mutation labels are not audited without the corresponding artifacts. Any follow-up chosen after results will be labelled exploratory.
