# AETHER v6.2 — Follow-on audit and repair addendum

**Date:** 1 December 2026  
**Classification:** development-only estimator/VOC audit. No confirmatory protocol, seeds, historical result, or gate criterion is changed.

## 1. Additional defects found

### 1.1 VOC assumed exactly two root groups

`GaussianBanditTree` accepted any partition of leaves into root groups, but `voc()` computed the unaffected competitor as `before[1 - group_index]`. This is only correct for exactly two groups. With three or more root groups, the global root value after a computation must compare the changed group against the maximum of *all* unaffected groups. The implementation now uses that maximum. A regression test covers static and dynamic VOC across three groups.

### 1.2 Estimator API did not make the sample-coupling condition explicit

The one-step estimator's computational-regret calculation pairs action values and selected actions row by row. If those rows reuse the same posterior samples that drove the planner's action selection, the result can be selection-coupled and is not a valid independent policy-evaluation estimate. The API documentation now explicitly requires independently sampled evaluation worlds and separate planner/evaluation RNG streams. Shape, finiteness, action-range and marginal-reduction input validation have also been tightened.

This is a caller-side independence requirement; software validation cannot prove that two externally supplied arrays came from independent random streams. The preregistration and raw run ledger must record the streams and sample provenance.

## 2. New regression tests

- Three-root-group static VOC.
- Three-root-group dynamic VOC.
- R_comp and total-regret input alignment/range validation.
- Non-finite baseline rejection in marginal-reduction estimation.

## 3. Software validation

The complete test suite passes **56 tests** in the current container using `PYTHONPATH=src python -m pytest -q`. This is software validation only. It does not establish canonical baseline fidelity, estimator calibration, G1 superiority, allocation headroom, or end-to-end runtime feasibility.

## 4. Independent BAMCP-to-exact-DP diagnostic

A separate development-only calibration was run on 24 small horizon-3 Beta-Bernoulli instances generated with a fixed development seed. At each root, the exact DP action values were computed and the action selected by BAMCP was scored against those exact values.

| BAMCP simulations | Mean exact root-action regret | Median regret | Exact-optimal root action fraction |
|---:|---:|---:|---:|
| 128 | 0.09272 | 0.00000 | 79.17% |
| 512 | 0.01190 | 0.00000 | 91.67% |
| 2,048 | 0.01190 | 0.00000 | 91.67% |
| 8,192 | 0.01190 | 0.00000 | 91.67% |

The same two instances remained suboptimal at 8,192 simulations. In one, BAMCP repeatedly selected `invest(context=0)` although exact DP preferred `invest(context=1)`; in another, it repeatedly selected `invest(context=1)` although exact DP preferred `invest(context=0)`. The exact action-value gap was 0.142857 in each case. The unchanged action under a 16x increase from 512 to 8,192 simulations is a diagnostic warning, not a success. This calibration ladder does **not** clear BAMCP fidelity or G1. It motivates a more granular action-value/backup audit and broader calibration across posterior states, not only initial roots.

## 5. Gate status remains unchanged

- G0: independent expert review outstanding.
- G1: not passed.
- G2: incomplete; estimator calibration across independent evaluation worlds and uncertainty intervals remains required.
- G3: not demonstrated.
- G4: canonical fidelity and tuning parity incomplete.
- G5: workload-specific end-to-end deadline and runtime feasibility incomplete.
- G6: preregistration not frozen; no confirmatory seeds generated.

## 6. Integrity and evidence boundary

The changes are confined to the separate v6 development copy. P0–P11, Track A v3, Track B v4/v5, and all prior v6/v6.1 outputs remain unchanged. The 24-instance BAMCP calibration is development-only and must not be pooled with the corrected 32-root G1 pilot or used as confirmatory evidence.

### 4.1 UCT exploration diagnostic

A separate 24-instance development tuning set compared UCT exploration constants 0.5, 1.0, 1.4, 2.0 and 3.0 at 2,048 simulations. The selected candidates (1.0, 2.0, 3.0) were then checked on a disjoint 24-instance development holdout. On that holdout, exploration 2.0 and 3.0 selected the exact-DP-optimal root action on all 24 instances; exploration 1.0 did so on 21/24. The raw results are in `results/dev/bamcp_exact_dp_calibration_v6_2.json`.

This is encouraging small-instance calibration evidence, not a general fidelity certificate. The tuning and holdout tasks are only horizon 3 with two contexts. It does not repair or override the negative Arena-Deep G1 comparison, does not establish longer-horizon convergence, and must not be treated as confirmatory. Exploration 2.0 is a candidate for further development testing only.
