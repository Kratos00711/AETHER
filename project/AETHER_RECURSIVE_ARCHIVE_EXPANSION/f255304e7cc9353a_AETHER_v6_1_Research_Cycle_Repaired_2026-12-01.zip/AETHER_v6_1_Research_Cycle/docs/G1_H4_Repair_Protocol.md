# AETHER v6 — G1 and H4 repair protocol

## 1. Why v5.2/v5.3.1 are not sufficient

The v5.2 G1 contrast uses a latent-quality-informed full-chain accuracy quantity against a chance-level shallow policy. Its B1 and depth-2 labels coincide by construction; they are not separately executed planner baselines. v5.3.1 independently reproduces the one-shot complementary-diagnostic benchmark, but the benchmark still has no sequential computation tree for BMPS, Dynamic VOC, IDS/V-IDS, KG, or BAMCP. It therefore cannot close the literature-baseline gap.

v5.3.1 improves H4 by interrupting a process at 10 ms and timing root construction, allocation, transitions, and scoring. This is a valid software deadline for that benchmark, but not hard real-time certification and not evidence about an end-to-end sequential metareasoning allocator with the missing canonical baselines.

## 2. New primary benchmark: sequential hidden-dynamics planning

Use a finite-horizon, partially observed, persistent-parameter environment. A latent parameter \(\theta\) controls both transition and reward probabilities; it is sampled once per episode and remains fixed. Agents receive only the public state, history, and posterior. They may perform domain actions and explicit information actions. Information gathered early changes later action values; rewards can be delayed; the same latent parameter affects multiple future decisions. The horizon ladder must include exact-DP calibration instances and larger instances where exact Bayes-adaptive DP is infeasible under the declared compute cap.

The benchmark must be designed so that:
1. B1 posterior-mean greedy and depth-d expectimax are genuinely executed algorithms, not aliases to chance.
2. The selected full planner beats both by a preregistered practical margin on development seeds before confirmation is permitted.
3. A posterior draw used by a planner is independent of the true episode parameter; planners never see true \(\theta\).
4. Every action and computation cost is counted. The benchmark records both planning simulations and end-to-end wall-clock.
5. The same initial posterior, public history, true-world seed, action budget, and wall-clock budget are paired across methods.

## 3. G1 necessity gate

**Primary contrast:** independent canonical BAMCP (root-sampled MCTS over the Bayes-adaptive information state) against (a) exact posterior-mean one-step greedy B1 and (b) depth-d expectimax with a preregistered depth and leaf evaluator. Also include exact Bayes-adaptive DP on small calibration instances. No chance-policy alias is accepted as an expectimax implementation.

Gate rule: the lower endpoint of the paired 95% root-cluster CI for normalized reward improvement must exceed a development-derived minimum effect \(\delta_{nec}>0\) against both B1 and depth-d expectimax. \(\delta_{nec}\), depth, leaf evaluator, simulation budget, seed count, and analysis code must be committed before running the gate. If it fails, redesign only on development seeds; no confirmatory seed generation.

## 4. H4 end-to-end deadline gate

H4 compares the AETHER marginal-\(R_{comp}\)-reduction allocator with equal split and the strongest deployable allocation baseline under a fixed wall-clock budget. A supervisor process enforces a hard software cutoff: terminate the child process at deadline, mark timeout, and assign the preregistered fallback outcome. No post-hoc penalty after computation completes. Time region includes posterior update, planning, allocator overhead, environment stepping, scoring, and logging. Use paired root seeds and report timeout rates, p50/p95/p99/max, decisions completed, throughput, and quality conditional/unconditional on deadline success. Run on pinned hardware and record CPU, OS, Python, load controls, and repetitions.

This is still not hard real-time OS certification. The claim is limited to a reproducible process-level deadline on the declared hardware/software stack.

## 5. Stop conditions

No fresh confirmatory run until G0 definitions review status, G1, G2 estimator calibration, G3 allocation headroom, G4 baseline fidelity, G5 runtime/power, and G6 freeze all pass. A gate failure is reported, not repaired by changing a threshold after observing the result.


## 6. v6.1 source-audit amendment (1 December 2026)

The original Arena's PROBE returned the same single Bernoulli observation as HARVEST, while HARVEST also paid reward. That made PROBE dominated. The v6.1 benchmark now defines PROBE as a paid batch of `probe_batch_size=3` Bernoulli diagnostic trials; HARVEST remains one reward-bearing Bernoulli trial. Exact DP uses the Beta-Binomial predictive distribution. The true-world evaluation and BAMCP simulation use the same observation contract but independent random streams.

A source-level BAMCP defect was also fixed: newly encountered nonterminal child states are registered in the UCT tree before rollout. Without this, later simulations could not traverse deeper nodes. The previous v6 BAMCP pilots, including the reported horizon-3 exact-DP agreement, are invalid for canonical-fidelity claims.

Corrected v6.1 G1 development pilot (H=8, K=4, probe batch=3, 32 roots 83001–83032, BAMCP 1,024 simulations, exploration 1.4): BAMCP mean return 3.8175; depth-2 expectimax 4.06875; paired difference -0.25125, percentile bootstrap 95% CI [-0.931875, 0.445]. G1 remains not passed. See `BAMCP_Fidelity_Audit_v6_1.md`.
