# AETHER v9.10 — Evidence Closure and Research Readiness Audit

**Active branch:** `current/v6.2`  
**Date:** 2026-12-06  
**Scope:** documentary, provenance, statistical-method, and claim-boundary audit. This version does not execute the confirmatory BEB/BFS3 matrix and does not manufacture scientific findings.

## Executive result

The v9.10 audit created an 18-item evidence-gap ledger. Nine documentary/provenance items are closed; nine remain open. “Closed” means that the specified source or artifact was checked and the claim boundary recorded. It does **not** mean a scientific hypothesis was confirmed. Overall research readiness remains **OPEN / NOT READY FOR CONFIRMATORY CLAIMS**.

The S3 supplement ambiguity was rechecked against the retained PDF itself. Its displayed dispersion expression is a mean squared deviation, while the prose calls the quantity a standard deviation; the z-statistic then uses `σ_d`. The one-sided alternative `μ_d > 0` is defined for `d = score(A) − score(B)`, so A/B ordering is consequential. No canonical interpretation is selected. The issue is preserved as an explicit blocker rather than silently repaired.

The reference Lua files independently confirm `N=500`, `gamma=0.95`, and `T=250` for each of GC, GDL, and Grid in both accurate and inaccurate configurations. This grounds the 500-MDP allocation in the checked-in reference configuration, not in a claim that the paper prose alone states the numeric value.

## Work completed (18 substantive audit tasks)

1. Re-opened and extracted the retained S3 supplement PDF.
2. Re-examined the displayed dispersion expression and documented its variance/standard-deviation ambiguity.
3. Re-examined the S3 z-statistic notation and its dependence on an unambiguous `σ_d` estimator.
4. Recorded the one-sided `Hα: μ_d > 0` direction and the required A/B contrast convention.
5. Reassessed the F6 formula-count timeout history; no successful completion evidence was found.
6. Re-audited the original safe-simulation flag placement against the checked-in native CLI source.
7. Preserved the historical GAP-06 discrepancy without modifying historical artifacts.
8. Rechecked accurate Lua experiment configuration values and source hash.
9. Rechecked inaccurate Lua experiment configuration values and source hash.
10. Rechecked BEB `--beta` and the recorded beta=1.0 smoke provenance.
11. Rechecked BFS3 K/C/D CLI mapping and recorded smoke settings.
12. Revalidated the 500-MDP-per-experiment allocation and the distinction between 6,000 condition trajectories and 1,500 unique test MDPs.
13. Reaffirmed the accurate/inaccurate shared test-experiment pairing rule and the separate need for aligned stochastic observations.
14. Rehashed the 24 artifact bindings already audited across the 12-condition matrix; v9.09 reported 24/24 matches.
15. Reaffirmed that no common algorithm-independent native work counter supports compute-normalized BEB/BFS3 fairness claims.
16. Reconciled resource measurement semantics: wall time, CPU time, and sampled process-tree RSS remain distinct; sampled RSS is not exact OS high-water memory.
17. Reconciled pilot versus confirmatory status and preserved Track A's five failed registered hypotheses as negative historical evidence.
18. Implemented a fail-closed evidence-ledger validator, tests, machine-readable closure ledger, validation output, and research-readiness report.

## Evidence status

| Status | Count | Meaning |
|---|---:|---|
| CLOSED | 9 | Documentary/provenance checks completed with explicit claim boundaries |
| OPEN | 9 | Requires clarification, execution, or additional source verification |
| NOT_RESOLVABLE | 0 | No item was forced into this category in this pass |

The full item-level findings, bases, claim boundaries, and next actions are in `external_evidence/BBRL/evidence_closure_v910/V9_10_EVIDENCE_GAP_CLOSURE_LEDGER.json`.

## Explicit unresolved blockers

- **S3 interpretation:** displayed variance-like expression versus prose standard-deviation description; A/B direction must be frozen.
- **F6:** previous 120s and 240s attempts timed out; exact formula count remains unavailable.
- **GAP-06:** historical safe-simulation flag placement mismatch remains part of the provenance record.
- **Common work metric:** native BEB/BFS3 source does not expose a shared algorithm-independent work counter.
- **Confirmatory execution:** all 12 BEB/BFS3 matrix conditions remain unexecuted in the v9.08/v9.09 evidence state.
- **References:** complete bibliography metadata and claim-level citation audit remain for final paper preparation.

## Scientific claim boundary

The 500-MDP RandomAgent run is an infrastructure smoke test. The earlier BEB/BFS3 runs are pilots with different settings/seeds and do not constitute a paired confirmatory comparison. The v9.09 artifact identity audit proves artifact identity, not experiment execution. No significance, superiority, compute-normalized fairness, or successful independent reproduction claim is warranted from the present evidence.

Track A remains frozen historical evidence: its five registered hypotheses failed their acceptance criteria. Track B's prepared matrix remains a protocol artifact until its statistical analysis plan is resolved and the native conditions are actually run.

## Validation

- Evidence ledger: 18 entries; 9 CLOSED, 9 OPEN; overall OPEN.
- New v9.10 tests plus v9.09 robustness regression tests: **27 passed**.
- Python compilation and focused BBRL regression validation are recorded in the continuation state.

## Next gate

Before confirmatory execution: resolve or formally document the S3 analysis convention, freeze the A/B contrast and multiplicity plan, review the protocol, and then run the 12-condition matrix under the frozen resource policy. If authoritative S3 clarification cannot be obtained, the manuscript must label any alternative test as an explicitly chosen analysis rather than a reproduction of the supplement's exact test.
