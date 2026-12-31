# AETHER v6 — Independent Audit and Repair Addendum

**Date:** 1 December 2026  
**Classification:** development-only engineering and benchmark repair. This addendum does not authorize confirmatory experiments and does not change P0–P11, Track A, or Track B v4/v5 records.

## 1. Scope inspected

This audit inspected the complete uploaded v6 development archive, including its master plan, mathematical specification, baseline fidelity register, G1/H4 protocol, preregistration draft, source modules, tests, development JSON outputs, seed ledger, and SHA-256 manifest. The historical P0–P11/Track A/Track B dossier was also reviewed as the project-level sourcebook.

## 2. Repairs made

### 2.1 VOC prior/latent-world leakage

The previous VOC pilot initialized the planner's posterior means with the same values used as the latent ground truth. The planner therefore received the latent leaf values at initialization. The resulting simple-regret pilot was not a valid Bayesian computation-selection evaluation.

The corrected generator now:
- gives the planner a common known Gaussian prior for every leaf;
- samples persistent latent leaf values independently from that prior;
- generates computation observations around the fixed latent values plus measurement noise;
- evaluates the selected root against the latent root values;
- pairs all methods on the same latent world and observation-noise stream;
- records prior parameters, latent values, budget, and Monte Carlo sample count in raw output.

The earlier `voc_pilot_v6.json` remains preserved as historical development output but is superseded for inference. The corrected audit uses disjoint development roots 63009–63016.

### 2.2 Dynamic VOC computational implementation

The previous nested Monte Carlo calculation used Python-level loops over outer observations, candidate computations, groups, and inner samples. It was too slow for useful development sweeps.

The Dynamic VOC expectation is now vectorized. Only the root group containing the candidate leaf changes after that computation; the other group's value is constant. The implementation therefore samples the affected group's posterior maximum conditional on each candidate observation and compares it with the unchanged other-group value.

This is a computational refactor, not a claim of complete canonical fidelity. It still requires comparison against exact deterministic toy-tree calculations and published reference examples, plus Monte Carlo error analysis.

### 2.3 RNG stream separation

The true episode parameter and the BAMCP planner now receive domain-separated deterministic substream seeds derived from a cryptographic hash of the root seed and stream label. Observation outcomes use a separate observation stream. This reduces the risk that related arithmetic seed transformations create unintended coupling between the hidden world and planner randomness.

The planner API still does not accept the true parameter. Source-level and statistical independence checks remain required.

### 2.4 Deadline runner and test semantics

The deadline runner's result retrieval now waits briefly for the multiprocessing queue feeder after child exit, avoiding a false missing-result race. The successful-execution smoke tests use a 15-second allowance because the `spawn` process startup and serialization overhead are part of the measured interval in this environment. The 15-second value is a test harness allowance, not the scientific H4 threshold.

A 20-ms timeout test still verifies parent termination. The H4 architecture has **not** passed a workload-specific latency gate. In particular, spawning a new child for every episode is incompatible with very short deadlines on this runtime. A persistent-worker design or a declared, realistically achievable end-to-end deadline must be evaluated before H4 can pass. Do not cite the smoke test as H4 evidence.

## 3. Corrected VOC development pilot

Eight disjoint development roots (63009–63016), budget 8 computations per root, 250 outer Monte Carlo samples:

| Method | Mean simple regret | SD |
|---|---:|---:|
| Static VOC-greedy | 0.00904 | 0.02558 |
| Dynamic VOC-greedy | 0.04586 | 0.08279 |
| UCT | 0.02510 | 0.05054 |
| Random computation | 0.07170 | 0.09061 |

These eight-root values are descriptive debugging output only. They are not a ranking, not confirmatory, and not evidence that Static VOC is generally superior. The small sample and Monte Carlo estimator error are too large for such an interpretation.

## 4. Test status

The original archive's test suite was first invoked without adding `src` to `PYTHONPATH`; collection failed because the package was not installed. Re-running with the source path configured exposed two genuine deadline smoke-test failures: a 3-second timeout was shorter than cold `spawn` startup plus worker execution in this environment.

After the repairs and test-harness correction, the complete suite is re-run and its exact result is recorded in the release report. A passing unit suite establishes only the tested code properties, not algorithmic superiority or baseline fidelity.

## 5. Manifest integrity

The original SHA-256 manifest included a hash entry for itself. A manifest cannot contain a stable hash of its own complete bytes. The regenerated manifest therefore excludes itself and explicitly documents that convention. Every other file in the package is hashed.

### 2.5 Meta-router and allocator input validation

The meta-router now rejects non-finite component reductions, invalid costs, invalid cost prices, and reductions larger than the declared remaining component cap. It does not select actions with non-positive estimated marginal benefit. The shared allocator now validates numeric inputs, skips expired tasks even during the minimum-share pass, uses deterministic tie-breaking, and stops discretionary allocation when all remaining marginal reductions are non-positive.

## 6. Research status unchanged

- G0: independent human expert review remains outstanding.
- G1: not passed; BAMCP has not reliably beaten depth-2 expectimax in the existing development pilots.
- G2: only partial toy checks; full estimator calibration remains open.
- G3: not yet demonstrated for the v6 deployable allocator.
- G4: canonical baseline fidelity and equal tuning-budget audit remain open.
- G5: full integrated runtime/power gate remains open.
- G6: no confirmatory freeze or confirmatory seed manifest exists.

No confirmatory seeds were generated or consumed. Historical P0–P11, Track A, Track B v4/v5, and previous v6 development outputs were not overwritten.


### 2.6 BAMCP tree expansion and PROBE observation semantics

A second source audit found that the v6 BAMCP implementation rolled out from newly encountered child states without registering those states in the UCT tree. Later simulations therefore failed to traverse deeper nodes. The child-registration defect is fixed in `bamcp.py` and `bamcp_chain.py`; search diagnostics and tests now verify multi-level expansion. See `BAMCP_Fidelity_Audit_v6_1.md`.

The original Arena also gave PROBE and HARVEST the same single Bernoulli observation, while HARVEST additionally paid a reward. PROBE was dominated. v6.1 now uses a three-trial Beta-Binomial diagnostic batch for PROBE and a single reward-bearing Bernoulli observation for HARVEST. Exact DP, BAMCP, and true-world evaluation were updated.

The corrected G1 pilot on 32 development roots still does not pass: BAMCP minus depth-2 expectimax mean = -0.25125, bootstrap 95% interval [-0.931875, 0.445]. BAMCP does beat B1 in this pilot, but that is not sufficient for G1. Previous BAMCP/PROBE pilots are retained but invalid for claims under the corrected semantics.


### 2.7 Static Bayesian semantics guard

The Arena's discounted pseudo-count option (`learning_rate < 1`) is not an exact posterior update for a static latent Beta-Bernoulli parameter. Exact Bayes-adaptive DP and canonical static-parameter BAMCP now reject discounted-count configurations. Forgetting must be tested as a separate approximate/nonstationary model with its own generative assumptions; it is not pooled with the static Bayesian benchmark.


## Latest verification after v6.1 semantics guards

The final v6.1 test run passes **53 tests** with `PYTHONPATH=src`. The test suite includes Beta-Binomial probe semantics, BAMCP child-node registration, static-Bayesian/forgetting separation, allocator validation, and deadline supervision. This remains software validation only.
