# AETHER v6.60 — Canonical baseline fidelity and master-plan coverage audit

**Date:** 3 December 2026  
**Base:** complete v6.59 integrated workspace  
**Classification:** source/code/test audit plus one validation-boundary repair; no algorithmic performance experiment  
**Gate impact:** G4 remains OPEN / NOT PASSED; no other gate changes.

## Executive result

The active workspace contains substantial baseline-specific implementation and numerical validation. It does **not** yet contain a complete, paper-scale, independently reviewed, matched-budget baseline suite. The correct publication posture is role-specific panels with explicit exclusions—not one universal leaderboard and not a blanket statement that all canonical baselines are implemented.

One concrete contract defect was found and repaired: `ids_high_precision_reference.py` documented an audited domain of 2–5 arms with every Beta shape parameter at least 0.5, but its runtime validation accepted any strictly positive shape. The implementation now enforces the documented `>= 0.5` boundary. The prior sub-0.5 precision-doubling test was replaced by an exact-boundary acceptance / just-below-boundary rejection test. This is a fail-closed scope repair, not a change to the IDS policy estimator.

## Role-specific coverage matrix

| Comparator | Role / action type | Implemented scope in active package | Verified evidence present | Material deviations / outstanding work | v6.60 disposition |
|---|---|---|---|---|---|
| BMPS (Callaway et al.) | Metalevel computation selection | One-parameter Beta-Bernoulli and multi-option independent Beta-Bernoulli feature policies; VOI1, VPI, VPI-sub, cost; GP-BO; exact metalevel DP and blinkered reference; mandatory STOP horizon semantics | Formula tests, multi-option VPI definition regression, horizon tests, disjoint train/selection/test protocol tests | Paper protocol is encoded but not executed at full scale; full `k=2..5`, `h=25`, cost grid, paper-scale train/selection/test budgets, independent replication of BO settings, exact-DP/blinkered policy comparisons and matched overhead remain incomplete. MC feature error and tuning parity require full audit. | **Partial canonical task implementation; not paper replication; G4 blocked.** |
| Static VOC / VOC(phi) | Metalevel computation selection in MCTS/PST | (a) restricted independent-Gaussian root-group tree with one-step static VOC and quadrature reference; (b) correlated-Gaussian posterior plus stochastic-transition PST static recursion and Definition-3 VOC(phi); persistent UCT rollout sampler integration exists in v6.26 | Hand-calculated stochastic backups, Gaussian posterior algebra, quadrature-vs-MC checks, rollout calibration diagnostics, stopping-rule semantics | Full paper Algorithm 1 and paper benchmark/tuning grid are not reproduced. UCT rollout samples are adaptive/non-stationary; v6.27 dependence audit reports bias/coverage concerns. Rollout likelihood calibration, depth-7/128-arm convergence, compute accounting and end-to-end parity remain open. | **Source-aligned partial implementation; not full canonical benchmark.** |
| Dynamic VOC / VOC(psi) | Metalevel computation selection with future computation value | Restricted independent-Gaussian deterministic root-group tree; nested MC for expected maxima; independent deterministic quadrature reference in that restricted case | Dynamic quadrature cross-checks and replicate MC error diagnostics; explicit all-zero versus noisy nonpositive stopping semantics | Not integrated into the stochastic correlated PST/UCT rollout benchmark. No full paper search-graph implementation, paper benchmark suite, full convergence/bias grid or matched wall-clock/tuning audit. | **Restricted numerical reference only; canonical paper-level baseline incomplete.** |
| IDS | Object-level information acquisition | Independent Beta-Bernoulli arms; posterior-MC estimates of expected regret and mutual information; two-point mixture optimizer | Direct posterior-statistic quadrature; arbitrary-precision cross-check over declared domain; optimizer randomized enumeration tests | No full canonical policy-level benchmark replication, broad reward/belief family, matched tuning or runtime parity. MC error of online decision probabilities must be included in policy evaluation. | **Restricted canonical specialization; policy-level acceptance incomplete.** |
| V-IDS | Object-level information acquisition | Independent Beta-Bernoulli arms; variance information `Var(E[Y_a | A*])`; same two-point mixture search | Conditional-reward calculation repair, direct reconstruction tests, quadrature and high-precision cross-check | Same policy-level and budget gaps as IDS; keep variance information distinct from mutual information in reporting. | **Restricted canonical specialization; policy-level acceptance incomplete.** |
| KG | One-step information acquisition / ranking | Exact one-step KG for independent Beta-Bernoulli arms | Exhaustive Bernoulli outcome enumeration and invalid-input/permutation tests; exact two-step DP counterexample clarifies myopic horizon | It is a one-step index, not a multi-step planner. No Gaussian/correlated-belief or policy-level benchmark integration and no matched budget/runtime comparison. | **One-step canonical specialization; scope-limited.** |
| BAMCP | Bayes-adaptive sequential planning | Root-sampled posterior model held fixed per simulated trajectory; persistent belief-history UCT nodes; separate planner/environment RNG; static Beta-Bernoulli Arena semantics | Child-node registration/depth tests, tiny exact-DP action calibration, discounted-posterior rejection, corrected 32-root development result | Full source-level paper audit, independent toy reference replication, UCT selection/backup parity, tuning-budget parity and multi-regime evaluation remain open. Corrected pilot did not beat depth-2 expectimax; G1 is not passed. | **Repaired implementation, canonical fidelity still under review; no superiority claim.** |
| Generic finite-MDP UCT / `hierarchical_ucb` | Diagnostic search comparators | Generic finite-MDP UCT toy reference; separate restricted hierarchical-UCB heuristic | Toy structural tests and explicit labels | Neither is a source-faithful Gaussian VOC MCTS comparator. `run_uct` is a deprecated alias for hierarchical UCB and must never be labelled canonical UCT. | **Diagnostic/reference only; excluded from canonical G4 coverage.** |
| Thompson sampling / greedy / B1 / depth-d expectimax | Role-specific policy baselines | Implemented for object-level or sequential control tasks where applicable | Unit and evaluation tests in the active package | Each has task-specific assumptions; depth-d expectimax must be separately implemented and given matched tuning/runtime budget. They are not substitutes for computation-selection baselines. | **Applicable panel baselines; full parity still to be documented.** |

## Findings requiring explicit treatment

### 1. No universal leaderboard

IDS/V-IDS/KG select environment-level information-gathering actions; BMPS and VOC select internal computations; BAMCP selects object-level actions in a Bayes-adaptive planning tree. These action spaces and information structures differ. The master plan's role-specific panels are retained. A comparator is `N/A` outside its supported task; no ad hoc adaptation is to be relabelled canonical.

### 2. UCT coverage is not closed

The generic finite-MDP UCT reference and `hierarchical_ucb` do not satisfy the Sezener–Dayan Gaussian search-graph baseline contract. The active package has substantial PST, Gaussian posterior and rollout-sampler groundwork, but documented rollout non-stationarity/bias and incomplete paper protocol prevent G4 acceptance.

### 3. BMPS protocol code is not evidence of a completed replication

The protocol helper encodes paper-reported partition budgets and a reduced smoke test verifies orchestration. The full arm-count/horizon/cost grid and independent paper-scale execution have not been run. Do not describe the helper as a reproduction result.

### 4. IDS high-precision reference boundary repaired

The high-precision reference's stated support boundary is 2–5 arms and all Beta shape parameters `>= 0.5`. Before v6.60, code checked only strict positivity, allowing callers to request unsupported sub-0.5 cases. Runtime validation now matches the documented domain. The v6.10 SciPy logit reference remains the broader numerical route for some sub-0.5 inputs, but fail-closed integration behavior still applies and does not establish a universal parameter envelope.

### 5. Matched budgets remain unverified

The package contains protocol and tuning helpers, but no complete evidence that all applicable methods received the same development roots, configuration-evaluation count, information access, computation allowance and end-to-end wall-clock budget. Equal simulation count and equal wall-clock must be reported separately. End-to-end time includes inference, policy computation, meta-controller, environment transitions, scoring and logging.

## Acceptance checklist before G4 can pass

- [ ] Qualified independent reviewer signs off each comparator's canonical source formulation and the task-role mapping.
- [ ] BMPS full task grid and paper-scale train/selection/test protocol completed with disjoint partitions and independently checked outputs.
- [ ] Static/Dynamic VOC complete search-graph / UCT integration, rollout likelihood calibration, bias/convergence envelope and paper benchmark grid completed; or unsupported cells explicitly excluded from claims.
- [ ] IDS/V-IDS canonical posterior-statistic and policy-level replication completed on declared domains, with Monte Carlo decision error and runtime reported.
- [ ] KG remains explicitly one-step; task-level policy comparison uses a one-step role, with no multi-step optimality claim.
- [ ] BAMCP paper-level source audit and independent small-instance reference replication completed; development evidence against depth-d expectimax honestly reported.
- [ ] Tuning budgets, seeds, information access, computation units and wall-clock accounting matched or transparently bounded.
- [ ] Full integrated test suite completes in a suitable runtime; selected tests alone are not called a full-suite pass.
- [ ] Confirmatory protocol and seed manifest frozen only after G0–G5 pass.

## Validation performed in v6.60

- Corrected high-precision IDS reference domain guard.
- Added boundary tests for `0.5` acceptance and `0.499999` rejection.
- Added machine-readable baseline contract registry and tests preventing scope inflation (e.g. generic UCT marked canonical, KG labelled multi-step, or BMPS paper protocol marked executed).
- Ran selected comparator regression tests and Python compilation. Full integrated suite was not run in this increment.
- No environments, worlds, UCT searches, evaluation episodes, seeds, policy tuning or confirmatory runs were generated.

## Gate decision

**G4 remains OPEN / NOT PASSED.** The audit improves traceability and closes one code/documentation contract mismatch. It does not close canonical source fidelity, full paper-scale replication, tuning parity, matched compute/runtime accounting or independent review. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G6 NOT FROZEN.

## References already registered in `docs/References_v6.md`

- Callaway et al. (2018), *Learning to Select Computations*.
- Sezener & Dayan (2020), *Static and Dynamic Values of Computation in MCTS*.
- Russo & Van Roy (2018), *Learning to Optimize via Information-Directed Sampling*.
- Frazier, Powell & Dayanik (2008/2009), Knowledge Gradient.
- Guez, Silver & Dayan (2013), *Bayes-Adaptive Monte-Carlo Planning*.

## Exact v6.60 test record

- Baseline contract + high-precision IDS tests: 13 passed.
- IDS/V-IDS/KG regression group: 32 passed.
- BMPS regression group: 22 passed (one scikit-learn Gaussian-process kernel convergence warning in the reduced protocol smoke test).
- VOC + BAMCP regression group: 31 passed.
- Total selected comparator tests: 98 passed across four batches.
- `python -m compileall -q src tests experiments`: passed.
- An initial combined selected-test invocation exceeded the 300-second execution limit; rerunning in smaller groups produced the 98 passes above. The full integrated suite remains NOT RUN / NOT VERIFIED.
