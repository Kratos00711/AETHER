# AETHER current status — v6.2, 1 December 2026

## Scope

AETHER v6.2 is a separately versioned development copy. It is not a physical merge of the historical P0–P11, Track A and Track B repositories. Their evidence and seed histories remain immutable.

## New v6.2 repairs

- Generalized VOC's unaffected-root comparison from exactly two groups to any number of root groups.
- Documented the independent-evaluation-world requirement for computational-regret and total-regret Monte Carlo estimators.
- Tightened estimator input validation and added regression tests.
- Added a 24-instance exact-DP/BAMCP root-action calibration diagnostic; two persistent suboptimal selections remain under investigation.

## Validation

- Test suite: **56 passed**.
- Compile check: run as part of release verification.
- Hash manifest: regenerated for all package files except the manifest itself.
- ZIP archive: separately verified after creation.

## Research gates

| Gate | Status | Reason |
|---|---|---|
| G0 | Awaiting expert review | Cannot be self-certified |
| G1 | Not passed | Corrected BAMCP has not demonstrated the preregistered advantage over the strongest matched shallow planner |
| G2 | Incomplete | Independent-world estimator calibration and uncertainty quantification remain |
| G3 | Not demonstrated | Allocator headroom/fairness comparison remains |
| G4 | Incomplete | Canonical source-level fidelity and equal tuning budgets remain |
| G5 | Incomplete | Workload-specific end-to-end latency/power gate remains |
| G6 | Not frozen | No confirmatory protocol freeze or confirmatory seeds |

## Historical boundary

P0–P11 and Track A's original P9 confirmatory H1–H5 failures remain preserved. Track B v4/v5 outcomes remain version-specific and cannot be pooled with v6.2. Development pilots remain development pilots.

## Next required technical work

1. Audit BAMCP action-value backup and convergence across multiple reachable posterior states against exact DP.
2. Implement and calibrate the sequential EVPI / computation-policy-gap estimators on independent evaluation-world samples.
3. Validate Static/Dynamic VOC against published toy calculations and quantify nested Monte Carlo error.
4. Finish canonical BMPS, IDS/V-IDS, KG and BAMCP source-level fidelity and tuning parity.
5. Demonstrate allocator headroom against equal split and fixed-prior baselines on multi-agent workloads.
6. Replace cold per-episode process startup with a measured persistent-worker or equivalent end-to-end deadline architecture.
7. Only after all gates pass, freeze preregistration and create fresh confirmatory seeds.
