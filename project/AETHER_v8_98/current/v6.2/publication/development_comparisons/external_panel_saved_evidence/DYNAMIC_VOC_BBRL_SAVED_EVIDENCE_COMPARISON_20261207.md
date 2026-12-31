# Saved external-panel evidence: Dynamic VOC and BBRL

**Prepared:** 2026-12-07  
**Scope:** Read-only review of preserved development artifacts. No new seeds, simulations, benchmarks or confirmatory runs were created or executed. These records do not contain matched AETHER-versus-Dynamic-VOC or AETHER-versus-BBRL results.

## Decision

The saved records cannot establish whether AETHER is better than Dynamic VOC or BBRL. They support two narrow statements: (1) a tiny restricted-Gaussian-tree Dynamic VOC pilot compared static, dynamic, UCT and random policies on eight development seeds; (2) a one-seed BBRL smoke run exercised four BBRL algorithms for 100 steps. Neither contains an AETHER arm on the same locked task with matched information, tuning, resource budgets and held-out roots. Do not describe either as an AETHER head-to-head comparison or use it to claim superiority.

## Dynamic VOC: 8-seed restricted development pilot

Source: `results/dev/voc_pilot_v6_corrected_audit.json`. Classification in the file: “development-only corrected VOC pilot; not confirmatory.” Eight seeds (63009–63016), budget 8, 250 outer Monte Carlo samples. The stated setup gives the planner a known prior, samples latent values independently from that prior, and generates observations from the fixed latent world. Each seed has one row for static, dynamic, UCT and random; outcome is simple regret, so lower is better.

| Policy label in saved pilot | n | Mean simple regret | SD across seeds | Zero-regret seeds |
|---|---:|---:|---:|---:|
| Static | 8 | 0.00904 | 0.02558 | 7/8 |
| Dynamic | 8 | 0.04586 | 0.08279 | 5/8 |
| UCT | 8 | 0.02510 | 0.05054 | 5/8 |
| Random | 8 | 0.07170 | 0.09061 | 4/8 |

For descriptive paired differences, competitor regret minus static regret was: Dynamic +0.03682 (paired-t 95% interval [-0.04006, +0.11370]); UCT +0.01606 ([-0.03498, +0.06710]); random +0.06266 ([-0.02238, +0.14769]). Positive values mean higher regret than static. All intervals include zero; with only eight seeds these intervals are imprecise and should not be treated as confirmatory tests. This pilot’s labels are policies within the retained restricted implementation, not an AETHER-versus-canonical-Dynamic-VOC contest.

Interpretation limits: the separate source/fidelity audit says the retained implementation covers a restricted independent-Gaussian leaf/root-group tree. It does not reproduce the general Dynamic VOC MCTS setting, correlated priors, stochastic transitions, general graph dependencies, rollout/closure semantics, and full native stopping behavior. The saved pilot also has no AETHER row. Thus the relatively lower static regret in these eight worlds is not evidence that static is generally better, and the higher dynamic-policy point estimate is not evidence that AETHER beats Dynamic VOC.

## BBRL: one-seed algorithm smoke record

Source: `results/dev/bayes_rl_baseline_smoke_v778.json`. Classification: `DEVELOPMENT_ONLY_NOT_CONFIRMATORY`. All four records use seed 20261205 and 100 steps. The file reports these single-trajectory returns and planning-time summaries:

| Algorithm | Undiscounted return | Mean planning seconds | Reported p95 planning seconds |
|---|---:|---:|---:|
| BAMCP | 14 | 0.000542 | 0.000673 |
| BEB | 26 | 0.006441 | 0.006910 |
| SBOSS | 29 | 0.005205 | 0.009845 |
| BFS3 | 19 | 0.001265 | 0.001171 |

These are smoke outputs, not an estimate of expected performance. One trajectory per algorithm cannot characterize return variance, sensitivity to environment seeds, or task coverage. The timing values are exploratory instrumentation and do not establish equal-computation or equal-wall-clock treatment. AETHER is absent, and the evidence does not itself prove a frozen source-faithful BBRL protocol, canonical method configuration, resource parity, or a held-out comparison. In particular, do not infer that SBOSS is best from the largest single return.

## What a valid comparison would require

### Dynamic VOC panel

- Define one shared graph/tree task, prior, observation model, reward and legal computation actions.
- Implement and source-audit the intended Dynamic VOC method, including its dependencies, stochastic transitions, rollout/closure and method-native stopping/terminal choice.
- Specify an AETHER adapter on that same state/action model; keep policy information equal.
- Validate both methods against deterministic toy cases and exact references; check numerical convergence and decision stability.
- Pair held-out task roots and preregister the primary outcome. Measure equal native work and equal wall-clock in separate panels with isolated resource accounting.

### BBRL panel

- Freeze the BBRL task, benchmark/source version and license, selected BBRL algorithm(s), interface, horizon, reward and posterior-information contract.
- Establish that AETHER’s decomposition has a meaningful, implementable mapping to the same BBRL decision problem; otherwise treat it as an external robustness/transfer study, not a direct algorithm comparison.
- Match initial states, transition randomness, observations, training/tuning opportunity, episode budgets and evaluation roots. Declare resource caps and failure handling.
- Predeclare metrics, statistical analysis, RNG manifests, analysis code and environment/dependency hashes; resolve current P7/P8/P9 gaps and effective P11 status before confirmatory roots are created.

## Paper guidance and status

The Dynamic VOC pilot and BBRL smoke table may appear in an implementation/development appendix if labeled as such and accompanied by their limitations. They cannot support claims that AETHER beats Dynamic VOC, BAMCP, BEB, SBOSS, BFS3 or other methods. The main paper should state that matched external comparisons remain future work. These findings do not change Stage 2 gate status: P7/P8/P9 remain open and P11 conditional. No independent review or scientific acceptance is implied.
