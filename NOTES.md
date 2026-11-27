# Reading notes

The claimcheck paper separates formal verification (implementation meets contract) from specification faithfulness (contract captures intent). It translates an artifact into English without exposing the requirement, then compares that account with the requirement. The abstraction is valuable because a verifier cannot establish that a human's English intent was encoded correctly.

The paper evaluates Dafny contracts and Lean, Isabelle and Rocq propositions. Controls preserve meaning despite edits; semantic mutations are intended to change it. The paper reports stronger macro recall for a separated round trip, alongside a matched-information baseline and ablations. Those numbers belong to the authors; this project does not rerun those models.

Important qualifications: the model sweep uses a variant in which the judge also sees the artifact. The paper's Appendix C supersedes earlier runs that exposed mutation-bearing row names. Its limitations explicitly acknowledge that changing a constant or an inequality can occasionally leave a statement equivalent. Its rule-level claim about weakening universal to existential statements should not be generalized without a witness: equivalence depends on the predicate as well as the domain.

The public repository at main commit 8eb37fedc0acb5bc5f89efc3933cb3955268a4bd uses a batched informalize/compare path; pub commit f08cb41 was inspected separately. These snapshots are not assumed to implement the exact per-row settings in paper Table 2. README, package metadata, license, library entry, extraction helper and round-trip path were inspected; code reading was focused, not exhaustive across every evaluation/report file.

This follow-up treats known reference formulas as the oracle and checks mutation relations in four directions: loss/gain of legal inputs; extra/missing outputs on shared inputs. Domain checks are separate because a precondition restricting x to zero may preserve every remaining output while removing nearly the entire original input domain.

The reference contracts are manually authored integer formulas, inspired in part by the paper's square-root and swap illustrations, not imported benchmark rows. None is a verified translation of arbitrary natural language. A property about a contract's allowed behaviors does not establish that every legal input has an output; the auxiliary quantified check tests that separately.

Mutation traversal is Python AST breadth-first order (`ast.walk`), not textual token order. A changed numeric token can be redundant under another conjunct. The candidate table records the exact resulting formula so the operation is inspectable.

Reading coverage: all 15 pages of arXiv v1, including appendices and references, extracted with pdftotext -layout; warning about embedded font type did not prevent readable extraction. Read focused public source files and the full top-level README and MIT license. Excluded: unrelated fact-checking model runs, model execution, unavailable exact paper-suite reconstruction. The original imported Harvard record and tracker row were read as leads, not as completed work or verified application evidence.
