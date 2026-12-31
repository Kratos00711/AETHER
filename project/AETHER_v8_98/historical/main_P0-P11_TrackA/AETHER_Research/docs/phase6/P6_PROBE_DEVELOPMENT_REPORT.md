# P6 PROBE development evaluation

- Run ID: `AETHER-P6-DEV-2026-11-28-001`
- Seed manifest SHA-256: `bafe9c072ef602ef95a70612057069d0998fa4380038334e6a2cf934b4bc30dd`
- Configuration: `configs/phase6/probe.yaml`
- Development seeds: 64; horizon: 6
- Exact T1 Bayes-DP prior value: 0.800887

## T1 regret relative to the exact Bayes-optimal policy

| Policy | Mean return | Regret vs exact DP | Paired bootstrap 95% CI for regret |
|---|---:|---:|---:|
| exact_dp | 1.0938 | 0.0000 | [0.0000, 0.0000] |
| act_posterior_mean | 0.9531 | 0.1406 | [-0.2656, 0.5312] |
| B8_bamcp | 0.4688 | 0.6250 | [0.1719, 1.0469] |

## PROBE reuse-horizon sensitivity

| H_eff scale | Mean return | Regret vs exact DP | Paired 95% CI | PROBE rate |
|---:|---:|---:|---:|---:|
| 0.0 | 0.9531 | 0.1406 | [-0.2656, 0.5469] | 0.000 |
| 0.5 | 1.0469 | 0.0469 | [-0.4062, 0.4844] | 0.688 |
| 1.0 | 1.3906 | -0.2969 | [-0.7031, 0.1406] | 0.641 |
| 2.0 | 1.1094 | -0.0156 | [-0.4844, 0.4844] | 0.693 |
| 4.0 | 1.1406 | -0.0469 | [-0.5000, 0.4062] | 0.661 |

## Routing diagnostics

- Spearman(probe-fired, EVPI), episode-cluster bootstrap: `{'rho': 0.4263123879793354, 'episode_cluster_bootstrap_95_ci': [0.39772567337294124, 0.4550504705768136], 'bootstrap_replicates': 2000, 'clusters': 64}`
- Spearman(probe-fired, H_eff), episode-cluster bootstrap: `{'rho': 0.7044613779804288, 'episode_cluster_bootstrap_95_ci': [0.682564060729269, 0.7268822023369655], 'bootstrap_replicates': 2000, 'clusters': 64}`
- Decision records: 1920
- Probe rate by EVPI quartile: `[{'lower': 0.026837729565337698, 'upper': 0.13629144717130795, 'n': 480, 'probe_rate': 0.24375}, {'lower': 0.13629144717130795, 'upper': 0.20396096196780428, 'n': 480, 'probe_rate': 0.44583333333333336}, {'lower': 0.20396096196780428, 'upper': 0.30038146651850217, 'n': 480, 'probe_rate': 0.6625}, {'lower': 0.30038146651850217, 'upper': 0.36572288466166525, 'n': 480, 'probe_rate': 0.79375}]`
- Probe rate by H_eff quartile: `[{'lower': 0.0, 'upper': 0.6666666666666666, 'n': 896, 'probe_rate': 0.20647321428571427}, {'lower': 0.6666666666666666, 'upper': 1.6666666666666665, 'n': 512, 'probe_rate': 0.76171875}, {'lower': 1.6666666666666665, 'upper': 5.0, 'n': 512, 'probe_rate': 0.888671875}]`

## Interpretation and limits

Probe firing increases monotonically across the pooled EVPI and H_eff quartiles, and both episode-cluster-bootstrap rank associations are positive. Clustering by episode avoids treating repeated decisions/scales from the same sampled episode as independent observations. These pooled quartiles include the explicit H_eff sensitivity settings, so they remain descriptive rather than an independent confirmatory test.

The paired regret intervals for all PROBE H_eff settings include zero. The 64-seed development sample therefore does not establish a regret improvement over exact DP. B8 at 256 simulations per decision has a positive paired regret interval in this run; this is a warning about this compact BAMCP-style implementation/budget, not evidence that PROBE is superior to BAMCP. The exact DP value is an expectation under the prior, while the table reports realised paired episode returns; finite-sample mean returns can exceed that value.

The ESS fallback did not trigger in the uniform-prior experiment (mean ESS is approximately 352/512). Its low-ESS branch is exercised by a dedicated skew-prior unit test. PROBE uses exact one-step Q_a(theta), not the multi-step fixed-continuation Q used in a separate supporting study; H_eff uses a capped uniform context-frequency proxy of 1/3.

This is development evidence only. It does not establish superiority over BAMCP or Bayes-optimal probing outside T1, and it is not a confirmatory test-seed result.

The machine-readable result is `results/phase6/P6_PROBE_DEVELOPMENT_RESULTS.json`; the seed hierarchy is in `results/phase6/P6_DEV_SEED_MANIFEST.json`.

---

## Follow-up note — release 1.5.0

The T1-only scope described above is the historical P6 implementation report.
Release 1.5.0 adds a separate Arena-N-native PROBE planner and an opt-in P5
THINK→PROBE→ACT route; see `P6_INTEGRATION_AND_B8_SENSITIVITY_REPORT.md` and
`docs/PHASE0-6_SYNC_AUDIT.md` Section 9. The new path preserves the P5 hard-
deadline fallback and records posterior-model draws separately from rollout
simulation counts. It has unit and single-tick smoke coverage, not a
multi-episode Arena-N performance result. The original 64-seed T1 results and
their limitations above remain unchanged.
