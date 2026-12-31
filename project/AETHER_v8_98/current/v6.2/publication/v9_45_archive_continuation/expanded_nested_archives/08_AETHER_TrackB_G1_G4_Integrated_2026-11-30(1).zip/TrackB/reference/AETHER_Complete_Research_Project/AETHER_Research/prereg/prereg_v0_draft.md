> **SUPERSEDED HISTORICAL DRAFT (29 November 2026):** This file records the pre-freeze draft only. The frozen operational supplement is `prereg/prereg_v1.md`, with exact seed lists in `prereg/seed_manifest_test.json` and integrity binding in `prereg/freeze_integrity.json`. Do not use this draft to run P9.

# TRIAGE pre-registration — v0.2 draft (NOT FROZEN)

**Status:** Working draft only. This is not a preregistration record and no test seeds have been generated or inspected. H1–H5 below are transcribed from the supplied master plan, not newly confirmed. The owner must approve any estimator/formulation clarification before protocol freeze.

## 1. Research questions (preserved)

- RQ1: Do estimated `EVPI_theta` and `R_comp` match ground truth, and does only the finite-computation term fall as rollout budget rises?
- RQ2: Does TRIAGE-THINK save simulation computation versus fixed-budget and adaptive baselines at equal decision quality?
- RQ3: At equal total budget, does the global allocator reduce mean regret compared with equal split, and how does the gap change with number of agents?
- RQ4: Does probing reduce regret under opponent-policy change, and how close is TRIAGE to exact Bayes-optimal play in small T1 games?
- RQ5: Can pilot CRR statistics predict which held-out regimes benefit from adaptive computation?

## 2. Hypotheses (preserved from master plan)

- H1: In T1, estimator error for `EVPI_theta` is below a pre-set tolerance, `EVPI_theta` is flat versus rollout budget, and `R_comp` decays.
- H2: TRIAGE-THINK reaches decision quality within margin `delta` of the fixed high-budget reference using fewer simulations than Sequential Halving, KG-only and entropy-threshold baselines.
- H3: At equal total budget, the global allocator achieves lower mean regret than equal split, and the gap grows with N.
- H4: Under opponent-policy shift, TRIAGE with probing has lower cumulative regret than TRIAGE without probing; in T1 its regret is within `epsilon` of the exact Bayes-optimal policy.
- H5: Across at least 100 regimes, Spearman correlation between pilot CRR and realised savings is at least 0.6 on held-out regimes.

## 3. Metrics (preserved as proposed)

Primary as proposed in the master plan: normalized decision regret versus O1 (or O2 in T1), plus deterministic simulation count. Headline plot: regret versus simulations.

Secondary: estimator absolute/relative error, bias and interval coverage; agreement with reference action; chosen-action stability; wall-clock mean/median/p95/p99 on pinned hardware; deadline-miss rate; budget use; allocation fairness; THINK/PROBE/ACT frequencies; probe immediate regret and EVPI reduction; ESS; prediction Brier/NLL/ECE; CRR predictive Spearman/Kendall with bootstrap intervals.

## 4. Values not approved or unspecified

- `delta`: master plan suggests 2% of normalized regret after a pilot; **not confirmed**.
- `epsilon` for H4: not specified.
- T1 model, payoff matrix, prior, context semantics, observation model and horizon: proposal only; owner approval required.
- Exact finite-compute regret estimator: master plan's noisy-maximum expression is not accepted as ground truth in the Phase 0 audit; candidate target and validation are in `docs/research_design.md`; owner approval required.
- Exact train/dev/test seed lists: not created.
- Arena-N rules/regime grid: not finalized.
- Exclusion rules and sample size: choose from a development-only pilot, then freeze before any test-seed use.

## 5. Statistical and reproducibility protocol (master-plan proposal)

Pair methods by seed and scenario. For H2 use non-inferiority/equivalence testing (for example TOST or a confidence interval contained within `±delta`), not a plain difference test. For other comparisons use paired bootstrap confidence intervals and effect sizes; use Wilcoxon signed-rank if assumptions fail. Apply Holm correction across the pre-registered family. Report equal simulation-budget and equal wall-clock comparisons separately. Include failed runs and negative results.

Use independent train/dev/test policy and session sets; never split individual time steps/frames from the same opponent session across sets. Seed streams must be disjoint across experiments, regimes, agents and rollout streams. A test seed may be used once. Save source revision, config hash, package versions, CPU details and seed list with every result.

## 6. Freeze procedure

After a development-only pilot, the owner must approve and freeze estimator definition, payoff model, T1 horizon, `delta`, `epsilon`, seed lists, grids, sample size, exclusions and primary/secondary metrics. Freeze code/config/protocol, commit the preregistration and tag `prereg-freeze`. Do not touch test seeds before that point.
