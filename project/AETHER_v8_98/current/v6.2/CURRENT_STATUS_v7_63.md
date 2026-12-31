# AETHER v7.63 — Current Status

**Date:** 5 December 2026  
**Active branch:** `current/v6.2`  
**Parent checkpoint:** v7.58  
**Current increment:** v7.59–v7.63 canonical comparator reproduction start and gate-exit clarification

## 1. Completed

- **v7.59:** source-grounded reproduction registry for BMPS, IDS/V-IDS, KG, Static/Dynamic VOC and BAMCP. It separates source facts, current AETHER implementations, and blocking reproduction gaps.
- **v7.60:** implemented a source-aligned independent-Normal KG policy specialization with common known observation-noise variance, exact conjugate posterior update, one-step KG selection, fixed-budget terminal recommendation, deterministic common-random-number episode streams, and explicit latent-world fingerprint. This remains separate from the Beta-Bernoulli KG implementation.
- **v7.61:** ran a bounded development-only policy diagnostic: 256 worlds per arm-count condition (2 and 5 arms), 20 measurements, four policies (KG, posterior-mean greedy, Thompson, equal allocation), paired world/observation streams, and bootstrap intervals.
- **v7.62:** extracted and machine-recorded source protocol facts for BMPS, Sezener–Dayan bandit trees, and BAMCP. Unresolved author implementation settings and AETHER deviations remain explicit.
- **v7.63:** added `docs/AETHER_G0_G6_Exit_Criteria_and_Execution_Order_v763.md`, clarifying when G0–G6 pass and the boundary between readiness, freeze, confirmatory execution and final reproduction.

## 2. Development KG diagnostic

Primary endpoint: terminal opportunity cost (lower is better). Means over 256 development worlds:

| Arms | KG | Posterior-mean greedy | Thompson | Equal allocation |
|---:|---:|---:|---:|---:|
| 2 | 0.02754 | 0.06478 | 0.01834 | 0.02754 |
| 5 | 0.07639 | 0.21573 | 0.09823 | 0.10158 |

For two arms, KG and equal allocation coincide in this symmetric-prior setup, consistent with the source's two-alternative KG result. For five arms, KG beats posterior-mean greedy on this bounded diagnostic; the paired KG-minus-Thompson and KG-minus-equal-allocation bootstrap intervals include zero. This does not establish superiority or reproduce the full paper study.

Raw result: `results/dev/gaussian_kg_policy_development_v761.json`.

## 3. Canonical reproduction boundaries

- **BMPS:** source task/training/test counts are now recorded. The 5,000 additional episodes for five shortlisted vectors remain represented with both per-candidate and pooled-total interpretations because the inspected prose does not explicitly disambiguate allocation. Exact discrete cost vector, author BO settings and paper-scale k=2..5/h=25 reproduction remain open.
- **IDS/V-IDS:** existing posterior-statistic references remain restricted. Policy-level source task reproduction and MC decision-error/runtime matching remain open.
- **KG:** independent-Normal fixed-budget policy specialization is now implemented for development. Full source paper parameter/problem distribution and competitor suite are not reproduced; correlated-normal 2009 KG remains distinct.
- **Static/Dynamic VOC:** existing Gaussian-tree/PST and UCT rollout infrastructure is partial. The depth-7/128-arm paper benchmark, canonical VOI/Bayes UCT implementations, source parameter confirmation and rollout calibration remain open. Dynamic VOC(psi) is not a required comparator for the paper's stochastic bandit-tree panel, where the paper reports using VOC(phi).
- **BAMCP:** tiny AETHER Arena exact-oracle cases are not paper-domain replication. Double-loop, Grid5, Grid10 and Dearden's Maze remain to be implemented and evaluated under source priors, horizons and planning-time caps.

All comparator families remain `DEVELOPMENT_ONLY`.

## 4. G0–G6 status — unchanged

| Gate | Status | Main remaining condition |
|---|---|---|
| G0 | OPEN | Qualified independent human review of theorem/estimand and assumptions |
| G1 | NOT PASSED | Full planner must beat both executed B1 and depth-d expectimax by predeclared practical margin on paired development roots |
| G2 | OPEN / INCOMPLETE | Sequential, adaptive, nested-MC estimator calibration and reference-error coverage |
| G3 | OPEN / NOT DEMONSTRATED | Deployable allocator headroom/fairness under matched resources |
| G4 | OPEN / NOT PASSED | Canonical task/policy reproduction, tuning/resource parity, independent comparator sign-off |
| G5 | OPEN / INCOMPLETE | Full-path power/precision and end-to-end runtime feasibility |
| G6 | NOT FROZEN | Final preregistration and hash-frozen confirmatory manifests after G0–G5 pass |

**No confirmatory seeds, confirmatory experiments, tuning campaign, gate promotions or paper drafting.** Track B v4 remains frozen; historical Track A negative results and P0–P11 evidence remain unchanged.

## 5. Validation

- New KG and source-registry tests plus existing comparator regressions: **129 passed across the broader comparator-reproduction regression set (including 44 focused v7.59–v7.61 tests).**
- Current test collection: **802 tests**, zero collection errors.
- Python compilation and static parsing recorded in `diagnostics/CANONICAL_REPRODUCTION_AUDIT_v763.json`.
- The full 802-test suite was not run to completion in this increment; do not claim a full-suite pass.

## 6. Continuation

Read `STATE_v7_63_CONTINUATION.md`, `docs/AETHER_v7_59_to_v7_63_Canonical_Reproduction_Amendment.md`, and `docs/AETHER_G0_G6_Exit_Criteria_and_Execution_Order_v763.md`. The next highest-value comparator task is a source-faithful BAMCP Double-loop domain implementation and independent transition/prior validation, followed by the Sezener–Dayan depth-7 bandit-tree baseline panel. G0/G4 external sign-off remains a separate dependency; development can continue without it.
