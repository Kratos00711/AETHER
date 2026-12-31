# AETHER v9.29 — BMPS source-semantic fidelity audit

**Parent:** v9.28 Stage 2 protocol specification  
**Active branch:** `current/v6.2`  
**Classification:** source-to-code audit; development gate only  
**Decision:** BMPS comparator semantics are substantially represented in the local implementation, but the comparator is **not yet cleared as a faithful canonical reproduction**. No confirmatory seeds or runs were generated.

## 1. Scope and terminology correction

This audit concerns the published feature-linear BMPS policy described by Callaway et al. (2018), *Learning to Select Computations*, for the Bernoulli metalevel probability task. It distinguishes three objects that must not be conflated:

1. **BMPS comparator:** `bmps_multi_features`, `bmps_multi_voc`, `bmps_multi_action`, `run_bmps_multi_episode`, and `tune_bmps_multi_bo` implement the feature-linear policy / direct policy search comparator.
2. **AETHER candidate:** `choose_bounded_lookahead_action` (v9.26) is a truncated Bellman-lookahead policy evaluated against the exact finite-horizon DP. It is not BMPS.
3. **Exact oracle:** `exact_meta_dp` is a small-state finite-horizon diagnostic oracle, not a scalable competitor and not author code.

The v9.28 protocol correctly names these separately. This audit makes that distinction explicit because describing the depth-2 lookahead itself as “BMPS” would be scientifically incorrect.

## 2. Source-to-code conformance

| Published element | Local implementation | Finding |
|---|---|---|
| Independent Beta beliefs over Bernoulli arm means | `bmps_multi_features`, `run_bmps_multi_episode` | Aligned for independent-arm task |
| One computation reveals one Bernoulli observation for its associated arm | `run_bmps_multi_episode` updates only selected arm's Beta counts | Aligned |
| VOI1 from posterior-predictive success/failure update | `bmps_multi_features` computes predictive mean and expected best posterior mean | Formula aligned |
| Global VPI = E[max(theta)] − max(E[theta]) | posterior Beta Monte Carlo in `bmps_multi_features` | Formula aligned; finite-MC estimator |
| VPI-sub for computation/parameter relevance | one-hot arm relevance, max of sampled arm and best other posterior mean | Formula aligned for independent one-to-one relevance |
| Linear estimated VOC with weights on VOI1, VPI, VPI-sub and cost | `bmps_multi_voc` | Formula aligned |
| First three weights on simplex; cost weight bounded by horizon | `_validate_bmps_weights` | Must remain paired with contract tests; current prior audit reports aligned |
| Choose highest positive estimated VOC; otherwise STOP | `bmps_multi_action` | Aligned; strict `> 0` STOP rule |
| Direct policy search over weights | `tune_bmps_multi_bo` | Objective structure aligned |
| Episode reward | selected latent arm mean minus computation costs | Posterior-expected terminal reward in sampled latent world; must not be called sampled Bernoulli terminal reward |
| Horizon h includes final STOP | `run_bmps_multi_episode`, exact DP | At most h−1 computation actions |

## 3. Critical fidelity limitations

### 3.1 Not author-code reproduction

The current GP expected-improvement optimizer, Matérn kernel, white-noise term, candidate pool, initialization, stick-breaking parameterization, and posterior feature Monte Carlo sample count are implementation choices. The inspected paper text does not pin down all of these settings. The implementation therefore cannot be described as an exact author-code reproduction.

### 3.2 Paper protocol ambiguity

The source-level record preserves the reported structure: 10 BO iterations × 1,000 training episodes, five shortlisted weight vectors evaluated on 5,000 additional episodes, then 2,000 independent test episodes per cost/arm-count condition. The inspected prose does not resolve whether 5,000 selection episodes are per shortlisted candidate or pooled across the five. Both operational interpretations must remain explicitly labelled; neither may be silently promoted as canonical.

### 3.3 Cost grid ambiguity

The source supports the broad computation-cost range 10⁻⁴ to 10⁻¹. The exact discrete cost vector used in the paper's plots is not established by the local source audit. The v9.28 log-spaced seven-value vector is therefore a declared replication grid, not an author-confirmed exact grid.

### 3.4 Monte Carlo feature estimation

VPI and VPI-sub are estimated using finite posterior Monte Carlo draws. The code deliberately does not clip individual-draw differences or final estimates, avoiding positive bias near zero. However, Monte Carlo noise can affect action selection. Confirmatory use requires fixed, declared feature-MC settings, independent/reproducible streams, and sensitivity analysis of decision stability.

### 3.5 Reward interpretation and coupling

`run_bmps_multi_episode` samples latent arm means and returns `theta[selected] - spent`. This is a latent-world score, not a sampled terminal Bernoulli reward. The v9.28 protocol correctly sets posterior-best-arm mean minus costs as the primary metalevel return and latent selected-arm mean minus costs as secondary. The implementation/evaluator interface must expose both explicitly rather than allowing the current tuple return to be ambiguously interpreted.

### 3.6 Resource parity remains unproven

The paper-level BO budgets are encoded in the protocol runner, but no paper-scale reproduction or matched-resource run has been demonstrated. Tuning overhead, feature Monte Carlo, candidate training, shortlist validation, held-out evaluation, and orchestration must be separately accounted for. Existing v6.90 audit notes that residual tuning time is not pure GP time and that common-pipeline integration was incomplete at that checkpoint. Later changes must be checked before claiming closure.

## 4. AETHER depth-2 candidate is a different policy

The v9.26 bounded lookahead uses exact posterior-predictive Bellman recursion for up to two computation decisions, with posterior-best-arm mean at the truncation boundary. It is a task-specific approximation to finite-horizon DP. It does not use BMPS's learned linear feature weights or BO policy-search procedure. The v9.27 75-cell development grid supports depth 2 as a provisional AETHER candidate only; it does not establish superiority over BMPS and does not validate the BMPS implementation.

## 5. Gate decision

| Gate | Result |
|---|---|
| Formula-level feature semantics | PASS, code-audit level |
| One-hot computation/parameter relevance | PASS for independent-arm benchmark |
| Positive-VOC / STOP decision convention | PASS |
| Beta-Bernoulli episode update semantics | PASS |
| Exact paper BO hyperparameter reproduction | NOT ESTABLISHED |
| Exact paper discrete cost grid | NOT ESTABLISHED |
| 5,000-episode shortlist interpretation | AMBIGUOUS |
| Terminal reward reporting interface | NEEDS EXPLICIT DUAL METRIC |
| Paper-scale execution | NOT RUN |
| Matched-resource parity | NOT DEMONSTRATED |
| Independent semantic review | PENDING |

**Disposition: BLOCKED for confirmatory BMPS comparison.** The local implementation may be called a *paper-aligned BMPS feature-linear implementation with declared optimizer/MC choices*; it may not be called an exact author-code reproduction or fully faithful canonical reproduction until the unresolved items are closed.

## 6. Required closure actions before Stage 3

1. Add an explicit episode result object containing both posterior-expected metalevel return and latent-world selected-arm score; preserve legacy API only through a clearly named compatibility wrapper.
2. Verify the exact published cost points from source figures/tables or retain the seven-point vector as a labelled replication grid.
3. Implement and report both `per_candidate` and `pooled_total` shortlist-budget variants unless authoritative evidence resolves the ambiguity.
4. Freeze GP/BO/MC settings as transparent implementation choices and run feature-MC decision-stability sensitivity tests.
5. Verify common-resource accounting for tuning, training, selection, and test; include all overhead and no hidden work.
6. Obtain independent source-semantic review before protocol freeze.
7. Only then update Stage 2 gate and request authorization for fresh confirmatory seeds.

## 7. Tests and execution status

This increment is a source/code audit only. It does not claim a new test run, paper-scale run, external reproduction, or confirmatory evidence. Previously recorded v6.65 numerical quadrature tests and later BMPS regression results remain historical test evidence; they are not rerun or relabelled here.

## Primary source

Callaway, F., Gul, S., Krueger, P., Griffiths, T. L., & Lieder, F. (2018). *Learning to Select Computations*. UAI 2018. https://www.auai.org/uai2018/proceedings/papers/269.pdf
