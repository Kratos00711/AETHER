# AETHER v6.40 — Per-state UCT visitation instrumentation audit

**Active line:** v6 remains the active development line.  
**Classification:** development replay of v6.37 deterministic seed design; not independent replication or confirmatory evidence.

## What changed
- Extended `extract_uct_policy` to return exact `visited_state_keys` and per-state `state_visit_counts`.
- Serialized these fields in every candidate record and policy-map record.
- Added explicit visited-state fraction and fallback-state fraction diagnostics.
- Decomposed pairwise policy disagreement into common-visited states, full maps, one-sided visitation, and jointly fallback states.
- Kept the v6.37 exploration grid frozen: 0.5, sqrt(2), 2.0.
- Replayed the existing deterministic world/search seed design; no new independent replication and no retuning.

## Main findings
- 18,432 candidate records and 18,432 policy maps generated.
- Depth 3 actual decision-state coverage: 100% in all 6 model/coefficient cells.
- Depth 4 mean coverage: 99.66%–99.99%; some individual candidate runs visited 5/6 states (83.33%).
- Fixed LEFT fallback means jointly unvisited states do not produce fallback-only action disagreement.
- Common-visited disagreement closely tracks full-map disagreement at depth 4 because one-sided visitation is rare.
- Strongest positive regret association remains depth-3 correlated Gaussian c=0.5 (r≈0.450; 95% world-bootstrap interval [0.302, 0.615]) and depth-4 Uniform c=sqrt(2) (r≈0.405; interval [0.162, 0.626]).
- Most other intervals include zero. Associations remain heterogeneous, exploratory and non-causal.

## Validation
- 10 targeted tests passed in 0.72 seconds.
- Python compilation passed.
- 5,000 world-bootstrap draws per common-visited Pearson association.
- Full integrated test suite: NOT VERIFIED.

## Gate status
G0 independent mathematical review outstanding. G1 NOT PASSED. G2 OPEN. G3 OPEN. G4 OPEN / NOT PASSED. G5 OPEN. G6 not frozen. No confirmatory seed manifest. No Gaussian rollout likelihood calibration claim.

## Next
v6.41 should analyze within-world replicate-level regret against common-visited disagreement, separating search-run variation from between-world difficulty. Retain frozen exploration settings and use new independent worlds only after a design and sample-size rationale are documented.
