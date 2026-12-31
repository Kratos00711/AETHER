# AETHER v6.39 — Coverage-aware robust association audit

**Active line:** v6 remains the active development line.  
**Classification:** development reanalysis of v6.38 deterministic replay; not independent replication or confirmatory evidence.

## What changed
- Reused all 18,432 v6.38 policy maps and candidate records.
- Recomputed policy disagreement with explicit distinction between fallback-inclusive map representation and actual UCT state visitation.
- Added Pearson, Spearman and Kendall tau-b association sensitivity.
- Added 5,000 world-cluster bootstrap draws for Pearson and Spearman intervals.
- Added state-key-depth-specific disagreement analysis.
- Preserved the frozen exploration grid (0.5, sqrt(2), 2.0); no retuning.

## Main findings
- All serialized policy maps represent the full possible decision-state universe (100% map coverage), because explicit fallback actions are included.
- This is not equivalent to actual UCT visitation. Actual mean search coverage is 100% at depth 3 and approximately 99.66%–99.99% at depth 4; some individual depth-4 candidate runs visited only 5/6 states.
- v6.38 did not serialize per-state visited masks. Therefore visited-only policy disagreement cannot be reconstructed; v6.39 does not pretend otherwise.
- Robust associations remain heterogeneous. Strongest cells include depth-3 correlated Gaussian at c=0.5 (Pearson 0.450; Spearman 0.471) and c=sqrt(2) (Pearson 0.316; Spearman 0.293), plus depth-4 Uniform at c=sqrt(2) (Pearson 0.402; Spearman 0.409). Most other intervals include zero.
- No causal or universal claim is supported. The analysis is a seed replay, not independent replication; intervals are unadjusted.

## Validation
- 19 targeted tests passed in 1.51 seconds.
- Python compilation passed.
- 12 association cells, 12 coverage cells, 18 state-depth cells.
- 5,000 world bootstrap draws per Pearson/Spearman association.
- Full integrated test suite: NOT VERIFIED.

## Gate status
G0 independent mathematical review outstanding. G1 NOT PASSED. G2 OPEN. G3 OPEN. G4 OPEN / NOT PASSED. G5 OPEN. G6 not frozen. No confirmatory seed manifest. No Gaussian rollout likelihood calibration claim.

## Next
v6.40 should instrument per-state visited masks and visit counts at source, so disagreement can be separated into common-visited, one-sided-visited and fallback-only states. Keep exploration settings frozen until this instrumentation is validated.
