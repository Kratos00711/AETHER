# AETHER v6.63 — DQN baseline variant and exact-DP resource feasibility

**Date:** 2026-12-03  
**Classification:** implementation development increment; small-instance resource probe; not paper replication or confirmatory evidence  
**Base:** complete v6.62 integrated workspace  
**Gate:** G4 remains OPEN / NOT PASSED

## 1. Source-grounded DQN contract

Callaway et al. (2018), Section 4.2.1–4.2.2, define the Bernoulli metalevel probability model as follows:

- Initial independent beliefs are `Beta(1,1)` for each of `k` arms.
- The metalevel actions are one computation per arm plus a STOP action.
- A computation on arm `i` increments `alpha_i` with predictive probability `alpha_i/(alpha_i+beta_i)` and increments `beta_i` otherwise.
- Each computation receives reward `-lambda`.
- STOP receives `max_i alpha_i/(alpha_i+beta_i)`.
- The horizon is `h=25` total metalevel actions, with the final action forced to STOP; at most 24 computations are allowed.
- The paper reports that its DQN was trained for 5,000,000 steps, corresponding to more than 200,000 training episodes, and evaluated on 2,000 test episodes for each cost × arm-count condition.

The main paper does **not** specify a complete DQN architecture, replay-buffer configuration, optimizer, learning-rate schedule, target-network update schedule, exploration schedule, or other implementation details sufficient to reproduce the exact DQN training run from the main text alone. It cites Mnih et al. (2015) and Dhariwal et al. (2017). Therefore v6.63 implements a transparent vanilla replay-based DQN variant for the source-defined metalevel MDP; it must not be described as an exact source-code reproduction of the authors' DQN.

Primary source: Callaway et al., *Learning to Select Computations*, UAI 2018, Sections 4.2.1–4.2.3, https://auai.org/uai2018/proceedings/papers/269.pdf.

## 2. Implementation delivered

New module: `src/aether_v6/bmps_dqn_v663.py`.

- State: normalized per-arm Beta shape parameters plus normalized remaining computation budget.
- Actions: `0..k-1` select an arm computation; `k` is STOP.
- Invalid actions are masked: when no computation budget remains, STOP is the only valid action, including in Bellman target maximization.
- Computation transition uses the posterior-predictive Bernoulli probability; computation reward is `-cost`.
- STOP reward is the maximum posterior mean.
- Finite-horizon undiscounted target by default (`gamma=1`).
- Replay buffer, online and target networks, Huber loss, Adam, gradient clipping and epsilon-greedy exploration.
- All architecture and training choices are explicit in immutable `DQNConfig` and included in run metadata.
- PyTorch is imported lazily and is an optional dependency; non-DQN parts of the package do not require it.
- The evaluation routine samples a latent Bernoulli world from the `Beta(1,1)` prior, follows the greedy learned policy, and reports realized terminal arm value minus computation costs.

The default config records the paper's 5,000,000-step budget but this is a configuration default only. v6.63 did **not** execute five million steps. All non-source-specified network and optimization choices remain implementation deviations pending supplementary-source verification or reviewer approval.

## 3. Small development DQN smoke test

A deliberately reduced single-condition development smoke used:

- `k=2`, total horizon `h=6`, computation cost `0.01`;
- 5,000 DQN environment steps (not 5,000,000);
- 500 independent evaluation episodes (not the paper's 2,000-per-condition test budget);
- one training seed and one evaluation seed;
- 64×64 ReLU MLP, replay capacity 10,000, batch 64, Adam learning rate 0.001, target update every 250 steps, epsilon linearly decayed over 3,000 steps.

Observed development-only outputs:

- training wall time: 7.178 seconds on the current CPU runtime;
- 1,288 completed training episodes and 4,501 gradient updates;
- evaluation mean realized return: 0.587924;
- evaluation standard error: 0.011727;
- exact metalevel-DP value for this small condition: 0.590833 (126 cached states).

This one-seed, one-condition smoke is not evidence of DQN convergence, paper-level performance, statistical equivalence to exact DP, or a baseline result. Its point estimate is shown only to demonstrate that the code path executes and produces a plausible finite output. The uncertainty is substantial relative to the point difference.

Raw summary: `results/dev/bmps_dqn_smoke_v663.json`.

## 4. Exact-DP small-instance resource probe

New helper: `src/aether_v6/bmps_dp_resource_probe_v663.py`. It calls the existing exact backward-induction implementation only on the bounded development grid `h ∈ {4,6,8}` and `k ∈ {2,3,4,5}` with unit Beta priors and cost 0.01. It records elapsed wall time, `tracemalloc` Python-allocation peak, and actual memoized state count.

| Arms | h=4 states / seconds / peak bytes | h=6 states / seconds / peak bytes | h=8 states / seconds / peak bytes |
|---:|---:|---:|---:|
| 2 | 35 / 0.0006 / 10,696 | 126 / 0.0012 / 26,688 | 330 / 0.0030 / 60,440 |
| 3 | 84 / 0.0007 / 17,832 | 462 / 0.0037 / 61,040 | 1,716 / 0.0177 / 330,384 |
| 4 | 165 / 0.0015 / 33,240 | 1,287 / 0.0172 / 220,984 | 6,435 / 0.0714 / 1,104,952 |
| 5 | 286 / 0.0025 / 59,624 | 3,003 / 0.0313 / 683,320 | 19,448 / 0.2366 / 3,570,872 |

The measured h=8/k=5 run visits 19,448 cached states and uses approximately 3.57 MB of Python-traced peak allocations. This is not a valid linear extrapolation to h=25. The combinatorial upper bound previously recorded for k=5/h=25 remains 131,128,140 states. `tracemalloc` does not capture all native allocations or process RSS. No h=25 or large-scale DP run was attempted.

Raw measurements: `results/dev/bmps_exact_dp_resource_probe_v663.json`.

## 5. Validation

- New DQN and resource-probe tests: 10 passed.
- Complete active BMPS test group (`tests/test_bmps*.py`): 48 passed in 4.80 seconds, with one existing scikit-learn GP convergence warning in the reduced protocol smoke test.
- Python compilation: checked separately for `src/aether_v6` and `tests`.
- Full integrated workspace suite: NOT RUN / NOT VERIFIED.
- No paper-scale DQN training, full BMPS grid, h=25 exact-DP sweep, new confirmatory seeds, or confirmatory experiment was run.

## 6. Fidelity and remaining blockers

1. DQN is now implemented as a transparent baseline variant, but exact author hyperparameters and source-code parity are unresolved.
2. The full 5,000,000-step training budget was not executed.
3. The paper's exact discrete cost vector remains unresolved; the seven-point geometric grid remains a proposal only.
4. BMPS feature-MC budget and GP/EI optimizer parity remain unresolved.
5. Full h=25 exact-DP feasibility is not established; no extrapolation from small probes is accepted.
6. Matched compute and end-to-end wall-clock budgets across BMPS, DQN, exact DP, blinkered, meta-greedy and full deliberation remain unimplemented as a complete audit.
7. A qualified independent reviewer has not approved the design.

## 7. Gate disposition

No gate is promoted. G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.

No confirmatory seeds or runs were generated. The DQN smoke and exact-DP resource probe are development diagnostics only.
