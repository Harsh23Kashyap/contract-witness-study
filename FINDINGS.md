# When an edit leaves the guarantee unchanged

This is a fresh local solver study on twelve authored integer-contract tasks. It is a follow-up motivated by claimcheck, not a reproduction of the paper's model results or an audit of its benchmark labels.

Of 108 planned task/operator combinations, 101 were applicable; seven had no numeral or inclusive boundary to edit. Z3 classified 43 as equivalent and 58 as changed. The equivalent group contains 36 original/control cases and seven of the 65 mutation candidates intended to perturb a specification.

Those seven matter for fixture construction. Four dropped conjuncts were redundant. Two changed numerals preserved the allowed behaviors. One tightened boundary was already implied by the exact functional result. For example, saturating increment over 0 <= x <= 9 already returns at least 1, so replacing r >= 0 by r > 0 changes the text but not the permitted outputs.

Twelve narrowed-input candidates changed their legal input domains while keeping the same postcondition on shared inputs. A comparison that checks only those shared outputs would call them equivalent. The domain-aware comparison rejects that inference. This is a deliberate baseline ablation, not a comparison against an LLM or an upstream implementation.

Every changed row has a concrete domain or behavior counterexample, independently evaluated by a separate Python expression interpreter. That interpreter also enumerated all input/output assignments in [-2,2]: it found a distinguishing assignment for all 58 changed rows and no contradiction to the 43 equivalence decisions. Finite enumeration corroborates the results; only the solver establishes unbounded equivalence of the encoded formulas.

Thirteen candidates admit a legal input with no output satisfying the candidate guarantee. Four auxiliary totality checks, all on square-root variants, returned unknown with a five-second per-query limit. The four domain/behavior queries deciding equivalence resolved for every row; the unresolved totality checks are preserved separately. Equivalent does not mean that implementability has been established by this run.

Selected cases: absolute value / dropped non-negativity admits x=-1,r=-1; saturating increment / strict boundary preserves meaning; maximum / input restricted to x=0 loses legal inputs even though shared-domain outputs match. These are chosen explanations, not population frequency estimates.

Limits: small authored fixtures, manual references, mathematical integers rather than machine overflow, no arrays/heaps, no Dafny/Lean compiler run, no model calls, no independent human labels and no held-out deployment claim. Changing the references changes the question being decided.

Next experiment (exploratory): adapt the four-query witness export to a consented subset of real benchmark mutations with available reference artifacts, then compare judgments with and without the distinguishing assignment. Keep row names out of model prompts; freeze that experiment and its evaluation split before running it.
