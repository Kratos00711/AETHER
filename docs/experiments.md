# Studies and evidence

## Track A: registered multi-agent evaluation

The original programme implemented a repeated Bayesian game, Arena-N, uncertainty estimators, THINK, shared allocation, PROBE and shift handling. Its five registered primary hypotheses did not meet their acceptance gates.

| Hypothesis | Archived main result |
|---|---|
| H1 estimator accuracy | Normalized RMSE 0.0178 at M=64, above the registered 0.01 tolerance |
| H2 THINK non-inferiority | Upper bound 0.0517, above the 0.02 margin |
| H3 global allocation | Global-minus-equal regret +0.0338, +0.0306, +0.0226 at N=16,64,256, favoring equal allocation |
| H4 PROBE improvement | Relevant paired intervals did not establish the registered gain |
| H5 CRR/savings relationship | Held-out Spearman rho about -0.2496, rather than the registered positive target >=0.60 |

Exponential forgetting had a useful secondary result in four tested synthetic shift regimes. That does not reverse the primary gates or establish a universally optimal forgetting factor.

## Track B: designed complementary-information benchmark

The benchmark was constructed to expose deferred value: complete diagnostic pairs or longer computation sequences can be useful even when isolated steps are not. It is a positive-control task, separate from Track A.

| Frozen v4 reported contrast | Effect | Archived 95% interval |
|---|---:|---|
| Full horizon vs B1/depth-2 reward | +0.2252 | [0.1652, 0.2852] |
| Adaptive vs fixed-three stopping net utility | +0.02897 | [0.02149, 0.03644] |
| Posterior-conditioned vs equal allocation | +0.11791 | [0.09809, 0.13827] |

**Historical qualification:** later source audits identified hidden-information/evaluator defects in parts of the frozen record. Corrected internal reproduction results must be labeled separately; do not quote every frozen estimate as an unqualified current validation.

The v9.13 corrected internal record reported G1 +0.21995, H2 +0.02070 and H3 +0.09238 under its correction protocol. Those are not the same experiment as frozen v4 or the later v9.17 comparison.

### Why the pair-aware fixed baseline matters

An equal split can spend queries on incomplete pairs. A stronger fixed comparator completes entire projects using public prior/stake ranking without adapting to screen outcomes. Existing-root analysis against this comparator was exploratory. A separate frozen 206-root v9.17 internal comparison reported:

- Adaptive mean net reward: **0.549225**.
- Pair-aware fixed mean: **0.516939**.
- Paired difference: **+0.032286**, CI **[0.025796, 0.038888]**.
- **65 wins, 136 ties, 5 losses**; identical query cost between methods.

## BMPS development

The local BMPS implementation and bounded depth-2 candidate were studied on a Beta-Bernoulli metalevel task. The 896-pair pilot used 4 arm counts × 7 costs × 32 worlds. All four adjusted arm-count intervals included zero; it does not establish general superiority.

Separate exact-DP grids check selected finite states. Separate resource-only records measure runtime/work and may omit rewards or some lifecycle stages. Quality, full-lifecycle resources and small-grid correctness are different claims.

## VOC, UCT and Bayesian RL

The archive also contains Gaussian/stochastic-tree VOC work, UCT disagreement diagnostics, IDS/KG references, canonical BAMCP-domain implementations and BBRL source/native pilots. Important restrictions include:

- UCT predictive diagnostics are often reanalyses of shared source worlds, not independent replications or causal effects.
- A known v6.42 stale archive caused reported experimental results to be marked unverified later.
- Native BBRL compilation/pilots are implementation evidence, not proof of complete paper-scale reproduction.
- The referenced saved VOC and BBRL panels contain no AETHER arm.

## Owning evidence

Start with the [research addendum](../project/AETHER_v8_98/current/v6.2/publication/ICMICS_2027_RESEARCH_PACKAGE_ADDENDUM_20261207.md), [completion ledger](../project/AETHER_COMPLETION_LEDGER.md) and [stage dossier](../project/AETHER_STAGE2_GATE_CLOSURE_DOSSIER.md). Keep study versions, comparator labels, outcome definitions, seed families and audit qualifications attached to numerical claims.
