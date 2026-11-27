# Project choices

1. RAG round-trip judge comparison: close to Harsh's previous work, but needs a carefully labelled benchmark, model credentials and an API budget. No keys were configured in this process. A model-free substitute would not test claimcheck's central model claim. Deferred.
2. Reanalyse the paper's predictions: useful for paired uncertainty and mutation-family controls, but the inspected main/pub snapshots contain earlier artifacts rather than an identified full 3,234-row post-name-fix suite. Avoid conflating those runs. Deferred pending artifact availability.
3. Solver-backed mutation audit: chosen. Author small integer reference contracts, mutate syntax, decide domain and behavior equivalence with Z3 and export concrete distinguishing assignments. A reusable local harness and browser explorer make the checks inspectable. It tests the mechanics of mutation validity, not natural-language faithfulness or model quality.

The useful decision is whether a mutation should be labelled changed before a judge is scored against it. No claim of novel solver methods or an upstream label error is intended. Initial implementation is local/free, without restricted data or cloud compute.
