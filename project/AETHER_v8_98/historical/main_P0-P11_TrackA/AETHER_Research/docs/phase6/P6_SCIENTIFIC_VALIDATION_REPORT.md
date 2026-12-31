# P6 scientific validation — development-only extension

- Run ID: `AETHER-P6-SCI-DEV-2026-11-28-001`
- Configuration SHA-256: `a3a41951546b54e324530f10acc82eaf8a9dd21c40398e7b86af44d1b676306c`
- Calibration episodes per policy: 12
- Paired Arena-N evaluation episodes: 24
- Policies: aggressive, defensive, reactive_counter, shift_aggressive_to_evasive
- Seed role: development only; no frozen test seeds accessed.

## Multi-episode Arena-N: THINK→ACT vs THINK→PROBE→ACT

- ACT mean total reward: 69.458
- PROBE mean total reward: 85.938
- Mean reward/event ACT vs PROBE: 0.847 vs 0.901
- Mean reward/served decision ACT vs PROBE: 0.917 vs 0.983
- Paired PROBE−ACT total reward: 16.479; episode-bootstrap 95% CI [9.667, 23.126]
- Paired reward/event difference: 0.054; 95% CI [-0.017, 0.122]
- Paired reward/served-decision difference: 0.066; 95% CI [-0.038, 0.164]
- PROBE route rate among served decisions: 0.647
- THINK simulations ACT vs PROBE: 7544 vs 9560
- Deadline-miss rate ACT vs PROBE: 0.248 vs 0.229
- THINK simulations (PROBE arm): 9560
- Posterior-model draws (PROBE arm, corrected six-context accounting): 1365504
- Allocation wall-clock total, ACT: 2.416s; PROBE: 4.732s
- ESS fallback resamples in the standard Arena-N episodes: 0
- ESS stress test: 26 fallbacks; 20736 posterior draws (six contexts counted); min ESS 15.41 < 32 threshold.
- Deadline overload stress: 8 agents, one batch/tick, 40 ticks; service counts [5, 5, 5, 5, 5, 5, 5, 5]; cached fallback preserved=True; PROBE skipped for unserved=True; allocator p95/p99=5913425/7297830 ns.
- Arena-N PROBE-vs-EVPI Spearman rho: 0.318; episode-cluster 95% CI [0.2825154434872146, 0.3545054111485598]
- Arena-N PROBE-vs-H_eff Spearman rho: -0.144; episode-cluster 95% CI [-0.19409527789165523, -0.09162955631073624]
- Arena-N PROBE-vs-(H_eff×EVPI reduction) Spearman rho: 0.846; episode-cluster 95% CI [0.8228959861812205, 0.864618869996407]
- Probe rate by EVPI quartile: [{'quartile': 1, 'n': 444, 'probe_rate': 0.5202702702702703}, {'quartile': 2, 'n': 444, 'probe_rate': 0.5225225225225225}, {'quartile': 3, 'n': 445, 'probe_rate': 0.6179775280898876}, {'quartile': 4, 'n': 445, 'probe_rate': 0.9280898876404494}]
- Probe rate by H_eff quartile: [{'quartile': 1, 'n': 362, 'probe_rate': 0.7900552486187845}, {'quartile': 2, 'n': 483, 'probe_rate': 0.6687370600414079}, {'quartile': 3, 'n': 778, 'probe_rate': 0.570694087403599}, {'quartile': 4, 'n': 155, 'probe_rate': 0.632258064516129}]
- Probe rate by joint information-value quartile: [{'quartile': 1, 'n': 627, 'probe_rate': 0.0}, {'quartile': 2, 'n': 261, 'probe_rate': 1.0}, {'quartile': 3, 'n': 445, 'probe_rate': 1.0}, {'quartile': 4, 'n': 445, 'probe_rate': 1.0}]
- H_eff frequencies were estimated per policy from separate multi-agent THINK→ACT pilot traces; held-out ACT-arm action-frequency error is reported by policy.

### Policy-level paired reward differences

| Policy | Mean PROBE−ACT reward | Episode-bootstrap 95% CI |
|---|---:|---:|
| aggressive | 0.354 | [-2.355, 3.105] |
| defensive | 9.562 | [6.188, 12.709] |
| reactive_counter | 1.229 | [-0.479, 2.917] |
| shift_aggressive_to_evasive | 5.333 | [1.062, 10.354] |

### H_eff context-frequency calibration

| Policy | Pilot-to-held-out total-variation distance | Held-out served decisions |
|---|---:|---:|
| aggressive | 0.041 | 188 |
| defensive | 0.090 | 677 |
| reactive_counter | 0.086 | 232 |
| shift_aggressive_to_evasive | 0.164 | 410 |

## B8 calibration against exact T1 DP

| Simulations per decision | Runs | Mean exact action regret | State-cluster 95% CI | Exact-action agreement | Agreement if action gap >0.05 | Zero-regret rate |
|---:|---:|---:|---:|---:|---:|---:|
| 256 | 75 | 0.0309 | [0.0159, 0.0481] | 0.507 | 0.778 | 0.720 |
| 512 | 75 | 0.0324 | [0.0120, 0.0566] | 0.480 | 0.667 | 0.760 |
| 2048 | 75 | 0.0131 | [0.0027, 0.0279] | 0.600 | 0.852 | 0.840 |

## Interpretation and limitations

The Arena-N routing diagnostic reports episode-clustered associations of PROBE with current EVPI and H_eff, and quartile firing rates. The overload stress also validates age-based tie-breaking among equal-urgency/equal-deadline agents; this does not override explicit urgency/deadline priority. This extension closes the missing multi-episode Arena-N measurement and expands B8 calibration over reachable T1 belief states. The exact T1 DP is an independent mathematical oracle for root action values; B8 is not claimed to be an independent second BAMCP implementation. Posterior-model draws and THINK simulations are counted separately because they are not interchangeable operations. Wall-clock is reported as an end-to-end allocator-call secondary metric on this machine, not a hardware-independent compute unit.
H_eff uses per-policy empirical action frequencies from separate multi-agent THINK→ACT pilot episodes. Held-out ACT-arm action frequencies are compared by policy using total-variation distance; shifting-policy TVD is the largest. The Arena-N marginal PROBE-vs-H_eff association is negative, while the joint H_eff×EVPI-reduction association is strongly positive; this is a real scope qualification, not a result to suppress. The Arena-N total-reward paired interval is positive, but reward/event and reward/served-decision intervals include zero. PROBE uses additional posterior-model sampling and allocator-call wall-clock is about 1.9× ACT, so equal-total-compute superiority is not established. The study is development-only. It does not establish confirmatory generalisation, a statistically reliable normalized Arena-N reward improvement, or superiority over BAMCP. The P6 master-plan gate is about routing behaviour and measured T1 regret; these results should be interpreted against that scope. Full raw per-episode/per-decision records and state-level B8 runs are in the JSON result.
