# AETHER current project status — 29 November 2026

**Project:** AETHER  
**Framework:** TRIAGE — Think, Probe, or Act  
**Authoritative research plan:** `source/TRIAGE_Master_Plan_v1.md` (byte-identical to approved master)  
**Current software release:** `aether-research` 1.8.0  
**Scope:** P0–P9 confirmatory execution complete; P10 cross-phase analysis complete; P11 preliminary novelty/related-work audit complete.

## Phase status

| Phase | Current implementation/evidence | Gate interpretation |
|---|---|---|
| P0 | Setup, runtime lock, claim chart, novelty materials and integrity checks | Local artifact/integrity gate passes. External novelty and red-team review remain open. |
| P1 | T1 repeated game and exact Bayes DP | Top-down and bottom-up solvers agree at H=4,6,8; H=8 enumerates 24,310 states. |
| P2 | Posterior model, rollout table, EVPI, computational regret and CRR diagnostics | CRR edge semantics are approved. Historical H1 evidence remains limited: the EVPI reference is numerical, and the full noisy multi-step split-sample claim is not established. P8 pre-registers a one-step operational tolerance for E1. |
| P3 | Arena-N, B0–B7, initial-state and broader state/trajectory prediction-relevance diagnostics | Exact synthetic-policy oracle benchmark only; no learned-predictor generalization claim. P8 adds test-only policy families and explicit held-out policy splits. |
| P4 | Decomposition-aware THINK router, cost-penalized and budget-constrained modes, KG references and controlled ablations | Functional/hard-budget gate passes. No historical superiority over B5/B6 is established; P9 E2 tests non-inferiority and simulation savings on held-out policies. |
| P5 | Shared-budget global heap allocator, four allocation baselines, sustained equal-budget N sweep, allocator-time study and precision reanalysis | Engineering gate passes. Historical development evidence only partially supported H3; P9 confirmatory H3 fails, with equal split beating global allocation at N=16,64,256 and no significant advantage-growth slope. |
| P6 | T1 PROBE, native Arena-N PROBE, ESS fallback, B8, per-policy H_eff calibration, multi-episode Arena-N evaluation, exact-DP B8 calibration and deadline-fairness stress | **Master-plan P6 development gate met.** No T1 regret advantage established; Arena-N normalized reward intervals include zero; no equal-compute superiority claim. B8 remains approximate and awaits independent review. |
| P7 | Forgetting sweep, row-wise BOCPD, abrupt/single-context/gradual/scheduled shifts, recovery metrics and PROBE-persistence ablation | **P7 development gate met:** recovery measurement completed on development seeds. λ=0.90 reduced cumulative normalized regret vs no forgetting in all four synthetic regimes. BOCPD did not cross its alarm threshold; the persistence ablation changed no routes. |
| P8 Freeze | E1–E7 operational supplement, frozen test-seed manifest, config/source hashes, integrity record, Git commit/tag `prereg-freeze` | **Freeze gate met.** The master plan is unchanged. The initial candidate seed family was retired after smoke-test exposure; the final confirmatory family is fresh and untouched. |
| P9 Full experiments | E1/E2, E3 amendment 2, E4–E7 complete; original E3 and amendment 1 streams retired without outputs | **Complete.** All seven result files are hash-bound in `P9_RUN_INDEX.json`; H1–H5 fail their primary gates. |
| P10 | Pareto curves, non-inferiority synthesis, phase diagram, shift/recovery analysis and claim ledger | **Complete.** `P10_CROSS_PHASE_ANALYSIS_REPORT.md` and machine-readable outputs are generated. |
| P11 | Related-work, novelty and naming audit | **Preliminary audit complete.** No firstness claim is defensible; independent expert review, external benchmark validation, venue and IP checks remain. |

## P7 development evidence retained

Run `AETHER-P7-SHIFT-DEV-2026-11-29-001` includes 40 paired development
seeds per regime, 960 runs, 150 decisions per run, and 5,000 bootstrap
replicates. It compares no forgetting, λ={0.90,0.97,0.99}, row-wise
categorical BOCPD (hazard 1/40), and a privileged oracle-known-shift reset
diagnostic. The oracle reset knows shift timing; it is not a theoretical
performance upper bound.

| Regime | No-forgetting mean cumulative normalized regret | λ=0.90 | Paired Δ (95% CI) |
|---|---:|---:|---:|
| Abrupt full model | 32.926 | 18.487 | -14.440 [-16.608, -12.313] |
| Abrupt single context | 21.787 | 17.482 | -4.305 [-6.378, -2.451] |
| Gradual full model | 31.133 | 17.097 | -14.036 [-15.867, -12.209] |
| Scheduled full model | 31.840 | 20.355 | -11.485 [-13.077, -9.993] |

These are development findings on synthetic Arena-N, not confirmatory claims
or evidence that λ=0.90 is universally optimal. BOCPD crossed its 0.25 alarm
threshold in 0 of 200 shift events. The P7 development recovery point estimates remain descriptive and were reported without bootstrap intervals; they are preserved as-is. P9 E6 adds seed-cluster confidence intervals for recovery status and delay.

## P9 confirmatory outcomes

- **E1/H1:** numerical EVPI reference is 0.313669 with Monte Carlo SE 0.000206 raw payoff units. The frozen 0.01 normalized EVPI RMSE tolerance fails for all M={4,8,16,32,64}; M=64 RMSE is 0.01783. EVPI is exactly flat across rollout budgets under the paired posterior draws, but R_comp does not decrease monotonically at every M. The full noisy multi-step split-sample claim remains untested.
- **E2/H2:** P4 THINK mean normalized decision regret is 0.16892 vs 0.13654 for the 512-simulation reference. The paired difference is +0.03238 (95% CI [0.01035,0.05532]); the one-sided 95% upper bound 0.05169 exceeds δ=0.02, so non-inferiority fails. THINK uses 11.76 simulations/decision vs 48 for B4/B5/B6/B7.
- **E3/H3:** global allocation has higher regret than equal split at N=16,64,256; N=4 is inconclusive. The global-minus-equal gap does not show a significant growth pattern with N. Global fairness is lower, and equal-wall-clock throughput is substantially worse.
- **E4/H4:** PROBE does not establish an improvement over ACT/IDS or meet the ε=0.02 exact-DP criterion. Arena-N normalized reward intervals include zero. B8 exact-DP calibration improves at 2048 simulations but remains approximate.
- **E5/H5:** held-out Spearman pilot-CRR vs quality-qualified savings is -0.250 (95% CI [-0.439,-0.046]); the registered 0.60 threshold fails.
- **E6:** λ=0.90 forgetting reduces cumulative normalized regret vs no forgetting in all four synthetic shift regimes after Holm correction; BOCPD alarm detection is 0/40 per regime at the registered threshold.
- **E7:** posterior sample-count sensitivity M={4,8,16,32,64} shows no monotonic regret improvement.
- **E3:** the original run was interrupted by the 300-second execution cap while marked started and produced no result file. All original E3 seed roots are retired. Amendment 1 was stopped before output because N4/N16 were unnecessarily inflated. Amendment 2 restores the historical precision-qualified counts (30,30,117,40), keeps all other E3 design elements unchanged, and uses a third fresh seed family with background execution.
- **E4–E7:** completed once using the untouched P8-frozen streams.

## P8 decisions and improvements

- E1–E7 were referenced by the master plan but not individually operationalized. `prereg/prereg_v1.md` supplies the explicit experiment map, sample sizes, estimands and statistical tests without editing the master plan.
- H2 uses the previously approved δ=0.02 normalized regret margin. H4 uses a separately named ε=0.02 normalized T1 regret margin. E1 uses a pre-registered 0.01 normalized EVPI RMSE tolerance against a 2,000,000-draw numerical reference; this is not an analytic EVPI result.
- P9 includes a one-step IDS baseline, a CRN-on/off ablation, a true M={4,8,16,32,64} sensitivity path, 120 held-out H5 regimes, and seed-cluster recovery intervals.
- Historical P6/P7 source files are preserved under `archive/pre_p6_source_snapshot/` and `archive/pre_p8_source_snapshot/` so recorded source hashes remain verifiable.
- The first candidate seed family was retired after reduced smoke tests touched its roots. It is not reused. The frozen manifest enumerates the retired roots and the separate final test family. E1/E2 consumed their assigned streams; E3's original streams are retired after interruption; E3 amendment 1 roots are retired; amendment 2 has its own manifest; E4–E7 streams remain untouched.

## P10/P11 interpretation

P10 shows that all H1–H5 registered primary gates fail. The strongest positive confirmatory result is λ=0.90 forgetting in the tested synthetic shifts; it does not establish a universal forgetting rate or BOCPD success. P11 finds substantial prior art in rational metareasoning, VOI/VOC, IDS, KG, MCTS and multi-agent metareasoning, plus an exact TRIAGE name collision in a 2026 arXiv preprint. The current work is **not ready for a full algorithmic research-paper submission** without stronger theory, an external benchmark, independent baseline review and a more precise claim.

## Explicit non-claims

- No novelty, firstness, or state-of-the-art claim.
- No learned opponent predictor generalization to real opponents or external games.
- No historical P4 superiority over B5/B6 or P5 superiority over local adaptive allocation.
- No established H3 benefit-growth-with-N result.
- No established T1 PROBE improvement over exact DP, IDS, or BAMCP.
- No successful BOCPD detection claim for the tested P7 development regimes.
- No H1 claim beyond the one-step fixed-continuation estimator until E1 and the full multi-step estimator limitation are resolved.
- H1–H5 did not pass their pre-registered primary gates; E6 forgetting is a bounded positive result on synthetic Arena-N only.
- No paper-ready novelty claim until independent expert review, external benchmark validation, and venue/IP checks are complete.

## Key artifacts

- Frozen master plan: `source/TRIAGE_Master_Plan_v1.md`
- P8 protocol: `docs/phase8/P8_FREEZE_PROTOCOL.md`
- P8 freeze report: `docs/phase8/P8_FREEZE_REPORT.md`
- Frozen pre-registration: `prereg/prereg_v1.md`
- Exact test seed registry: `prereg/seed_manifest_test.json`
- Freeze integrity: `prereg/freeze_integrity.json`
- P9 experiment map: `docs/phase9/P9_EXPERIMENT_MAP.md`
- P9 final execution report: `docs/phase9/P9_FINAL_EXECUTION_REPORT.md`
- P9 result index: `results/phase9/P9_RUN_INDEX.json`
- P9 seed-use ledger: `results/phase9/P9_TEST_SEED_USAGE.json`
- P10 cross-phase report: `docs/phase10/P10_CROSS_PHASE_ANALYSIS_REPORT.md`
- P10 claim ledger: `results/phase10/P10_CLAIM_LEDGER.json`
- P11 related-work audit: `docs/phase11/P11_RELATED_WORK_AND_NOVELTY_AUDIT.md`
- P11 BibTeX: `docs/phase11/references.bib`
- P9 original one-shot runner: `scripts/run_phase9_all.py`
- E3 amendment 1 seed manifest (retired): `prereg/amendment_E3_v1.json`
- E3 amendment 2 seed manifest: `prereg/amendment_E3_v2.json`
- E3 amendment 2 protocol: `docs/phase9/amendments/P9_E3_RUNTIME_AMENDMENT_2.md`
- P7 report: `docs/phase7/P7_SHIFT_VALIDATION_REPORT.md`
- Historical P0–P7 sync audit: `docs/PHASE0-7_SYNC_AUDIT.md`
