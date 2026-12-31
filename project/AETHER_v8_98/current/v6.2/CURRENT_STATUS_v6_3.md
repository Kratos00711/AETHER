# AETHER v6.5 — Current Status

**Updated:** 2026-12-01  
**Active development line:** v6.5  
**Historical sources:** P0–P11, Track A and prior Track B releases remain preserved and read-only.

## Software validation
- Full v6 test suite: **74 passed** (latest run: 14.14 seconds).
- Numerical validation hardened in `decomposition.py`.
- Added regression coverage for NaN, infinity, empty values, NumPy arrays and invalid error bounds.
- No historical or confirmatory data changed.

## G2 development diagnostic — new evidence

A finite latent-world calibration study has been added:
- Unique-best case: 2,000 Monte Carlo replicates at n=32..2,048.
- Tied-best case: 3,000 replicates at n=32..1,024.
- Plug-in EVPI and R_comp show opposite-signed finite-sample bias from the shared estimated max-mean reference, especially at small n and under ties.
- Sample-wise closure of R_total = EVPI + R_comp does not imply individually unbiased components.
- A unique-best influence-function normal interval is not a generally justified interval at exact ties.
- See `docs/G2_Calibration_Findings_v6_3.md`, `experiments/g2_plugin_estimator_calibration.py`, and `results/dev/g2_plugin_estimator_calibration_v6_3.json`.

**G2 remains open / not passed.** A tie-robust interval and bias-aware component estimator still need development and coverage validation, followed by sequential posterior-state calibration.

## Scientific gates — unchanged
- **G0:** independent human mathematical review outstanding.
- **G1:** not passed; BAMCP has not demonstrated reliable superiority to the registered strong shallow planner.
- **G2:** incomplete; finite-sample calibration, bias and confidence coverage remain to be established.
- **G3:** not demonstrated; shared-allocation headroom and fairness stress tests remain.
- **G4:** incomplete; canonical implementation fidelity and tuning parity remain.
- **G5:** incomplete; fully matched integrated comparisons remain.
- **G6:** not frozen; no confirmatory seeds generated.

## Immediate next work
1. Exact small-instance estimator calibration and confidence-interval coverage.
2. BAMCP root-action convergence ladder with paired instances and independent evaluation worlds.
3. Canonical reference-example checks for Static/Dynamic VOC and BMPS.
4. IDS/V-IDS/KG convergence and implementation-fidelity checks.
5. Allocator stress tests, including budget infeasibility, fairness, expired tasks and noisy marginal-value estimates.
6. H4 end-to-end deadline evaluation on declared hardware.
7. Update the preregistration only after development design is stable; freeze only after G0–G5.

## Reproduction
From this directory:
```bash
./run_tests.sh
```
Equivalent:
```bash
PYTHONPATH=src python -m pytest -q
python -m compileall -q src tests
```


## v6.4 — G2 interval repair and BMPS source correction (development only)

- Added tie-robust, finite-sample Bonferroni/Hoeffding confidence intervals for EVPI, R_comp and paired R_total under independent bounded evaluation worlds and independently sampled policy actions. The simultaneous action-mean construction does not require a unique best action.
- 1,000-replicate unique-best/tied-best calibration: empirical coverage 99.6%-100% across components and n=32..256; intervals are conservative and wide. This is limited finite-world evidence, not a proof of universal coverage or sequential-state calibration.
- BMPS audit found a substantive multi-option VPI bug: clipping each posterior draw's improvement at zero computed an expected positive part, not canonical VPI E[max(theta)] - max(E[theta]). Corrected and added a closed-form two-independent-Uniform-arm test (true VPI=1/6) plus formula regression.
- Full test suite: 81 passed. G2 remains OPEN; BMPS now also passes feature-level Beta(1,1) closed-form checks for VOI1, VPI and VPI-sub at k=2..5; full paper-task replication and tuning-parity validation remain outstanding.
- No confirmatory seeds generated or consumed; historical archives remain untouched.


## v6.5 — BMPS numerical fidelity hardening (development only)

- Removed clipping of finite-sample Monte Carlo VPI estimates at zero. Population VPI is nonnegative, but a finite sample can estimate it below zero; clipping would bias the feature upward.
- Added `bmps_multi_feature_diagnostics`, which returns raw VPI/VPI-sub Monte Carlo estimates and standard errors, with sample count and seed provenance.
- Added independent quadrature checks for non-symmetric Beta posteriors across k=2..5.
- Added tests for untruncated negative finite-sample VPI and invalid Monte Carlo counts.
- New audit: `docs/BMPS_Feature_Fidelity_Audit_v6_5.md`.

**BMPS verdict:** feature-level equations now have stronger numerical support. Full paper-scale task grid, h=25 protocol, BO training/validation budget, and independent test reproduction remain incomplete. Therefore G4 remains OPEN / NOT PASSED.

**Latest software check:** 85 tests passed. No confirmatory seeds generated; historical evidence unchanged.

## Next execution
1. Validate Static and Dynamic VOC against deterministic Gaussian-bandit-tree reference cases, including nested-Monte-Carlo convergence and estimator bias.
2. Complete BMPS paper-scale k=2..5, h=25, cost-grid and disjoint BO train/validation/test protocol.
3. Continue IDS/V-IDS/KG canonical posterior-sample convergence checks.


## v6.5 — Static/Dynamic VOC numerical hardening (development only)

- Removed clipping of finite-sample VOC estimates at zero; raw negative Monte Carlo estimates are preserved.
- Added `voc_diagnostics` for independent-replicate standard errors, including nested dynamic-MC variability.
- Added an explicit paper-style `stop_on_nonpositive` option to `run`; fixed-budget remains the default for the existing matched-budget pilot and is documented as such.
- Added regression tests for negative finite-sample VOC, replicate uncertainty reporting and stopping semantics.
- New audit: `docs/Static_Dynamic_VOC_Audit_v6_5.md`.

**VOC verdict:** a known upward-bias mechanism has been removed and uncertainty reporting improved. Full reference-table validation, nested-MC convergence, correlated-prior/general-tree fidelity and wall-clock overhead remain outstanding. G4 remains OPEN / NOT PASSED.
