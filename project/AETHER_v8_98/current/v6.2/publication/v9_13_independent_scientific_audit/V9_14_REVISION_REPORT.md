# AETHER v9.14 — Paired Null/Positive-Control Paper Revision

**Date:** 6 December 2026  
**Base:** canonical complete AETHER master archive v9.11 + v9.13  
**Active line:** `current/v6.2`  
**Classification:** manuscript reframing and exploratory comparator reanalysis; no new external validation

## Completed revisions

1. **Track A and Track B paired in one paper.** Track A is presented as the preregistered null study: all five registered hypotheses failed. Track B v4 is presented as a deliberately designed positive-control benchmark. The manuscript explicitly says the tracks are not pooled, do not share a common estimand, and Track B does not repair or validate Track A.
2. **Pair-aware fixed comparator foregrounded.** The fixed-prior allocator completes three entire diagnostic pairs under a signal-independent prior/stake ranking. With equal project priors and stakes `(1.0, 1.1, 0.9, 1.2)`, the fixed set is `(0, 1, 3)`. The [2,2,1,1] equal-share rule completes only two projects and is demoted to a secondary diagnostic.
3. **Comparator analysis recalculated on the existing corrected 64-root H3/H4 data.** Dynamic minus pair-aware fixed-prior: mean `+0.03018`, paired SD `0.04764`, percentile bootstrap 95% interval `[0.01893, 0.04178]`, descriptive one-sided paired t `t(63)=5.068`, `p=1.89e-06`. This contrast was not preregistered as primary. It is explicitly labelled post-hoc exploratory and must not be represented as confirmatory.
4. **BMPS and dynamic VOC superiority claims removed.** No proxy is labelled BMPS or dynamic VOC. The revised paper makes no superiority claim over BMPS, dynamic VOC, canonical IDS, BAMCP, or external systems. The paper is framed as a benchmark/evaluation paper.
5. **Abstract correction.** It states plainly that the corrected Track B run is an internal replication, not an independent confirmation.
6. **External testbed deferred.** No external testbed was available in the current frozen evidence. Adding one without a pre-specified domain, data, rights, protocol, and appropriate comparator would be scope expansion rather than a credible validation. The paper now explicitly states that external validity is unknown.

## Scientific cautions retained

- Original Track B G1/H2/G4 evaluator leakage remains disclosed; affected original estimates remain excluded.
- The corrected v9.13 run is an internal independent-implementation replication, not an unaffiliated lab replication.
- The new pair-aware comparator result is a reanalysis of the same corrected roots, not a fresh preregistered experiment.
- Track A's five-hypothesis null verdict remains unchanged; its bounded exponential-forgetting result is reported as limited support only.
- No claim of generalization, novelty of the decomposition identity, or superiority over excluded literature algorithms is made.

## Full test suite

<badge>PASS — 1,479 / 1,479 tests</badge>

Command: `CUA_DD_PYTHON_TOOL_WARM_SPREADSHEET_RUNTIME=false python -m pytest -q`  
Working directory: `current/v6.2`  
Environment: Python 3.13.5, pytest 9.0.2, NumPy 2.3.5, Linux 6.18.64.  
Elapsed: 161.48 seconds (2m 41s). No pytest timeout was set.  
Result: **1,479 passed, 0 failed, 1 warning**. The single warning is a scikit-learn Gaussian-process noise-level convergence warning in `tests/test_bmps_protocol_v616.py::test_protocol_uses_disjoint_train_selection_test_partitions`; it did not fail a test.

The first unrestricted attempt stalled in a subprocess test because the host spreadsheet-runtime startup hook was being inherited by Python child processes. The isolated test passed when the host warmup was disabled, and the full suite then completed cleanly with the environment setting above. The first clean full run surfaced one stale inventory assertion (expected 33 experiment scripts; current source tree contains 38). The audit builder already scanned all 38 and retained the 15-entry prior RNG inventory. The test expectation was updated to 38 and a drift note was added; no historical seed inventory or frozen experiment data was modified. The final clean full-suite run then passed all 1,479 tests. Raw output and machine-readable summary are preserved in `results/v9_14_full_test_suite_pytest.log` and `results/v9_14_full_test_suite_summary.json`.

## Files added

- `publication/v9_13_independent_scientific_audit/AETHER_TrackA_TrackB_Paired_Null_and_Positive_Control_Benchmark_v9_14.md`
- `publication/v9_13_independent_scientific_audit/results/v9_14_pair_aware_fixed_baseline_reanalysis.json`
- `publication/v9_13_independent_scientific_audit/V9_14_REVISION_REPORT.md`

The v9.13 manuscript, original Track A manuscript, frozen preregistration, historical raw data and prior evidence are retained unchanged.
