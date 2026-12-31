# P6 integration and B8 sensitivity follow-up

**Release:** AETHER 1.5.0  
**Date:** 28 November 2026  
**Evidence role:** Development-only; no frozen test seeds used.

## 1. Integration changes

P6 previously had a T1-only PROBE implementation. P5's shared allocator still
returned ACT and Arena-N's posterior has a different shape. This follow-up
adds a separate native Arena-N implementation rather than coercing posterior
arrays across testbeds.

- `src/triage/planners/arena_probe.py` consumes the Arena-N
  `DirichletOpponentModel` (six boss-action contexts × five player responses).
- It computes one-step posterior-sampled action values using Arena-N's payoff
  matrix, estimates EVPI, reweights samples by the observed response, measures
  ESS, and uses conjugate posterior resampling below M/4.
- `allocate_global(..., probe_enabled=True)` applies the P5 THINK allocator
  first and then chooses PROBE or ACT for served agents.
- The path is opt-in, so historical P5 baselines/results are unchanged by
  default. A hard-deadline miss preserves the cached/greedy fallback and skips
  PROBE posterior sampling.
- Allocation records expose route, PROBE value, EVPI reduction, H_eff, minimum
  ESS, posterior-model draws, and fallback resample count.

Posterior-model draws are not P5 rollout simulations. They are reported as a
separate cost unit. The shared simulation budget therefore does not yet
represent a fully equalised THINK+PROBE compute budget. A combined cost model
or end-to-end wall-clock study is still required.

## 2. B8 implementation checks and sensitivity

B8 now supports three rollout policies (`posterior_mean_greedy`, `random`, and
`epsilon_greedy`) and two root recommendations (`robust_child`, `max_mean`).
The following implementation checks were added:

- Deterministic output for a fixed seed and configuration.
- Legal root action and exact simulation/root-visit accounting.
- Option validation for rollout and root-recommendation settings.
- A one-step, strongly separated prior case where B8 with 4,096 simulations
  selects the same action as the independently implemented exact T1 Bayes-DP
  oracle.

The one-step oracle agreement is a targeted sanity check, not a validation of
multi-step BAMCP optimality or an independent second BAMCP implementation.

## 3. Expanded T1 development sensitivity

Run ID: `AETHER-P6-EXT-DEV-2026-11-28-001`  
Seeds: 32 new development seeds  
Horizon: 6  
Posterior models per PROBE decision: 128  
Bootstrap replicates: 4,000

### PROBE reuse-scale sensitivity

| H_eff scale | Mean paired regret vs exact DP | Paired 95% CI | PROBE rate |
|---:|---:|---:|---:|
| 0.5 | -0.281 | [-1.094, 0.500] | 0.708 |
| 1.0 | -0.281 | [-1.094, 0.531] | 0.708 |
| 2.0 | -0.281 | [-1.094, 0.500] | 0.708 |

All intervals include zero. The tested scales produced the same aggregate probe
rate and mean return in this small sample; this is a plateau in this particular
pilot, not evidence that the scale is irrelevant generally. Negative realised
paired regret is finite-sample variation and does not mean the policy exceeds
the Bayes-optimal DP in expectation.

### B8 budget and policy sensitivity

| B8 setting | Mean paired regret vs exact DP | Paired 95% CI |
|---|---:|---:|
| 256 sims, posterior-mean rollout, robust child | 0.719 | [-0.250, 1.688] |
| 512 sims, posterior-mean rollout, robust child | 0.063 | [-0.781, 0.875] |
| 512 sims, epsilon-greedy rollout, robust child | -0.031 | [-0.750, 0.719] |
| 512 sims, posterior-mean rollout, max-mean root | 0.125 | [-0.719, 0.938] |

The apparent improvement from 256 to 512 simulations is directionally
interesting but all intervals include zero and the sample is only 32 episodes.
No best configuration is selected or frozen from this run. The 512-simulation
variants also do not establish a reliable rollout or root-selection winner.

## 4. Validation and reproducibility

- Extended run configuration: `configs/phase6/extended_development.yaml`.
- Runner: `scripts/run_phase6_extended_development.py`.
- Results: `results/phase6/P6_EXTENDED_DEV_RESULTS.json`.
- Seed provenance: `results/phase6/P6_EXTENDED_DEV_SEED_MANIFEST.json`.
- Historical run-source hashes and current synchronized release hashes are
  recorded separately in the JSON result.
- New tests cover native Arena-N posterior dimensions, deterministic PROBE,
  no-reuse ACT behavior, allocator routing, a real ArenaN tick, deadline
  fallback preservation, B8 options, and exact-DP one-step action agreement.

## 5. Gate interpretation

**Engineering:** the Arena-N planner and opt-in P5 route are implemented and
unit-/smoke-tested. B8's deterministic/budget contracts and a one-step exact-DP
sanity case pass.

**Scientific:** P6's regret improvement remains unestablished. The new T1
sensitivity sample is small, intervals are wide, and no multi-episode Arena-N
PROBE comparison has been run. The 32-seed sensitivity run is not a
confirmatory sample and has not been used to touch frozen test seeds.

## 6. Remaining work before a confirmatory P6/P7 protocol

1. Run a multi-episode Arena-N THINK→PROBE→ACT study with paired development
   seeds, explicit context-reuse estimates, and a no-PROBE control.
2. Account for THINK simulations and PROBE posterior sampling in one declared
   compute-cost model; report end-to-end wall-clock as a secondary metric.
3. Compare B8 against a separately coded BAMCP reference or obtain independent
   researcher review of the implementation and tree semantics.
4. Increase development precision and freeze policy grids, margins, exclusions,
   and test seeds before any confirmatory run.
5. Retain exact T1 DP as the small-instance Bayes-optimal reference and do not
   use negative finite-sample regret as evidence of beating the oracle.
