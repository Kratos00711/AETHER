# AETHER v7.44–v7.48 Engineering Amendment

**Active branch:** `current/v6.2`  
**Parent checkpoint:** v7.43  
**Checkpoint:** v7.48  
**Date:** 2026-12-05

## Executive summary

This batch adds restricted toy-problem validation for selected comparator mathematics, deterministic property checks, local workload-scoped timing calibration, source-bound adversarial review evidence, and a loader/integration path for calibrated native-work contracts. It does not run confirmatory experiments, generate confirmatory seeds, tune policies, promote gates, or draft the paper.

## v7.44 — Independent toy references

Added `src/aether_v6/comparator_toy_validation_v744.py` and `tests/test_comparator_toy_validation_v744.py`.

- KG: one-step independent Beta-Bernoulli KG is checked against a separate posterior-predictive enumeration.
- IDS: production Monte Carlo statistics are compared with deterministic logit-line quadrature on a two-arm toy state.
- BMPS: exact metalevel DP is compared with a separate tiny Bellman recursion for independent Beta-Bernoulli arms.
- Gaussian VOC: a two-normal expected-maximum identity and a static two-leaf VOC are checked against independent quadrature and Monte Carlo.
- BAMCP: root visits, expansion, and horizon-depth invariants are tested. This is a structural check, not an independent exact planner oracle.

## v7.45 — Deterministic property grid

Added small fixed parameter grids for KG non-negativity/reference agreement, IDS winner-probability normalization and information non-negativity, and BMPS DP agreement with the independent recursion. These checks cover only the stated finite toy domain.

## v7.46 — Local native-work timing calibration

Added `tools/run_budget_calibration_v746.py` and `diagnostics/LOCAL_NATIVE_WORK_CALIBRATION_v746.json`.

The script uses warm-up calls, 11 timed replicates, and five calls per replicate. On the recorded Linux x86_64 / Python 3.13.5 CPU environment, measured median seconds per native unit were:

| Native unit | Median seconds per unit |
|---|---:|
| `bmps_posterior_arm_draws` | 7.347526041666666e-08 |
| `voc_leaf_computations` | 7.86404e-05 |
| `bamcp_root_simulations` | 2.6062275e-05 |
| `exact_dp_memoized_states` | 2.66172e-06 |

These factors are local engineering diagnostics for the exact fixed microbenchmarks and recorded machine/workload fingerprints. They are not transferable across hardware, configurations, or problem distributions; they do not establish scientific equivalence between algorithmic operations. Native counters remain visible and authoritative in their own units.

## v7.47 — Adversarial source review

Added `diagnostics/COMPARATOR_ADVERSARIAL_REVIEW_v747.json` and its builder. The review binds ten reviewed source/test files by SHA-256 and records five bounded findings. It explicitly states that no external reviewer was obtained. The review consists of independent mathematical toy references plus an adversarial internal source-to-code second pass, not an external independent audit.

The strongest checks are KG, IDS statistics, BMPS exact DP, and static Gaussian VOC. BAMCP validation is limited to structural invariants. No comparator receives universal canonical status from these tests.

## v7.48 — Calibration loading and budget integration

Added `src/aether_v6/local_calibration_loader_v748.py`. It validates the calibration artifact digest, schema, optional expected hardware/workload fingerprints, and positive conversion factors before constructing a `WorkConversionModel`.

A review of the v7.42 contract found that equal-wall-clock comparisons did not reject differing workload fingerprints. `compare_budget_evidence` now rejects `WORKLOAD_FINGERPRINT_MISMATCH` across budget modes. Regression coverage includes equal-wallclock workload mismatch, calibration tampering, hardware mismatch, and conversion-contract integration.

## Validation

- 766 tests collected.
- 28 focused tests passed across the new toy-reference/property/calibration/review/integration tests and the existing budget-contract suite.
- Python compilation passed; AST parse passed for 252 Python files; JSON parse passed for 1,302 JSON files.
- A broad ordinary-suite run again timed out after reaching approximately 56% progress. This is not reported as a pass. The v7.43 parent had 742/742 partitioned coverage; this batch's newly added and directly affected tests passed, but the complete 766-test partitioned rerun has not been completed.
- No remote CI, Windows/macOS, alternate Python version, GPU, or external reviewer validation was performed.

## Scientific and governance boundaries

G0 remains OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN. Toy references and local timing calibration do not satisfy G4, G5, or any confirmatory evidence requirement. Track B v4 and historical Track A/P0–P11 evidence remain frozen.
