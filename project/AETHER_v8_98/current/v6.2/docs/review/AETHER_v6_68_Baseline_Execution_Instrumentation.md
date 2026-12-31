# AETHER v6.68 — Baseline execution instrumentation

**Date:** 3 December 2026  
**Base:** complete v6.67 integrated workspace  
**Active line:** `current/v6.2`

## Purpose

Provide method-specific measurement adapters that emit the existing v6.64 vector resource record. This is an instrumentation layer and synthetic validation, not evidence that methods are canonical or resource-equivalent.

## Instrumented entry points

- Greedy, Thompson, KG, IDS and V-IDS single decisions (`measure_bandit_decision`).
- Multi-arm BMPS single decision and episode (`measure_bmps_multi_decision`, `measure_bmps_episode`).
- Exact count-state DP (`measure_exact_dp`), using the solver's reported cache-state count.
- DQN training and evaluation (`measure_dqn_train`, `measure_dqn_evaluation`), using agent-reported steps, episodes and computation counts.

Posterior Monte Carlo draws are counted as scalar arm-level Beta variates: IDS/V-IDS = `n_samples × arms`; Thompson = `arms`; BMPS feature integration = `mc_samples × arms` per decision. Exact KG and greedy have zero posterior MC draws. DP states are the actual reported memoized states, not an extrapolation.

## Measurement limitations

- Wall and CPU times are measured around the adapter call. They are not isolated hardware-counter measurements.
- Peak RSS and peak GPU memory remain `None`; process-lifetime `ru_maxrss` would not be a valid per-method peak. Use isolated subprocess or external profiler measurement before filling these fields.
- The bandit decision adapter measures one decision, not a full benchmark episode; such records deliberately leave `test_episodes` missing and cannot pass evaluation-panel parity preflight.
- DQN remains a transparent implementation variant, not verified author-code reproduction.
- The BMPS multi-option adapter's posterior draws count scalar Beta variates, not a generic FLOP-equivalent compute unit. DQN training records report per-call step deltas, not cumulative lifetime steps.
- The adapters require caller-supplied test-seed and evaluation-world SHA-256 manifests and explicit hardware/software fingerprints. A matching record does not establish equivalent scientific information or cost.

## Validation

New tests: **37 passed** across instrumentation, v6.64 resource accounting, v6.66 execution preflight, and v6.67 horizon-25 feasibility. AST compilation and package JSON validation passed. The full integrated suite was not run. No full benchmark, paper-scale training, h=25 DP sweep, confirmatory seeds, or confirmatory experiments were run.

## Gate effect

No gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
