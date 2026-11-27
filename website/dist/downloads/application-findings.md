# Application-policy extension

28 November 2026. This extends the original integer fixtures to six authored policies: stock reservation, pagination, capped retry delay, a single refund transition, a bounded queue and discounted charges. It is a new fixture study, not a reproduction of claimcheck model results or a production integration.

The protocol was written before evaluation. Of 54 planned arms, 52 were applicable: 19 equivalent and 33 changed. Two edits were inapplicable. No query was unresolved. A separate interpreter checked 39 saved behavior/domain assignments. The browser inventory policy agrees with an independently generated grid of 2,197 stock/request/remaining triples.

| Policy | Equivalent | Changed |
|---|---:|---:|
| Inventory | 3 | 6 |
| Pagination | 3 | 6 |
| Capped retry | 4 | 5 |
| Refund transition | 3 | 5 |
| Bounded queue | 3 | 5 |
| Discounted charge | 3 | 6 |

The inventory demo makes the distinction tangible: stock 8, request 3 and reported remaining 8 satisfies the weakened nonnegative-count check, but violates the required remaining count of 5. Restricting the input to zero stock instead rejects valid reservations. Both defects can be inspected without running a solver in the browser.

These examples demonstrate a use for semantic comparisons in policy review. They do not measure defect prevalence, English-to-contract fidelity, deployment safety, or duplicate-refund idempotence. The refund example is deliberately one state transition. Its English scope clarification is recorded in APPLICATION_PROTOCOL.md; formulas were unchanged.

Reproduce with `uv run python scripts/run_applications.py`, validate with `uv run python scripts/check_applications.py`, and check browser arithmetic with `node --test website/application-model.test.mjs`. Full assignments and source hashes are in results/applications.json. The original protocol, source and 101-row results remain separate.
