# AETHER Track B v4 — exploratory robustness and ablation report

**Classification:** post-confirmatory exploratory analysis.  
**Confirmatory protocol:** unchanged.  
**Seed use:** all analysis roots are fresh, disjoint from historical, v4 development and v4 confirmatory seed families.  
**Do not interpret these analyses as preregistered hypothesis tests.**

## 1. Scope

After the frozen v4 confirmatory run was complete, we carried out exploratory checks on allocator screen misspecification, alternative allocation references, allocator-score weight, and stopping-policy query price. These analyses are explanatory and hypothesis-generating. They do not replace or modify H1, G2, G3, H2, H3 or H4 decisions.

The first paired weight-ablation run (v2) is invalidated because its generator copied one latent quality and one screen signal across all four projects within each root. It is preserved under `quarantine/` with an explicit invalidation note. Only corrected v3 is interpreted.

## 2. Allocator robustness under screen-model misspecification

A 2,000-root independent sample was generated for each true screen sensitivity in `{0.60, 0.75, 0.90, 0.95, 0.99}`. The dynamic policy continued to assume screen sensitivity 0.95. Each root comprised four independently drawn project qualities/signals with stakes `(1.0, 1.1, 0.9, 1.2)`. We compared the dynamic allocator with (a) the preregistered round-robin equal split, (b) a fixed-prior allocator, and (c) a rotating pair-complete reference that completes three projects and omits one project in a root-independent rotation. The third reference is pair-complete but is **not** an optimized or information-aware policy.

| True screen sensitivity | Dynamic − round-robin equal | Dynamic − fixed prior | Dynamic − rotating pair-complete |
|---:|---:|---:|---:|
| 0.60 | +0.07603 [0.07237, 0.07969] | +0.00631 [0.00405, 0.00863] | +0.01504 [0.01186, 0.01819] |
| 0.75 | +0.08861 [0.08504, 0.09224] | +0.01943 [0.01715, 0.02169] | +0.02960 [0.02656, 0.03255] |
| 0.90 | +0.10449 [0.10092, 0.10796] | +0.03470 [0.03248, 0.03688] | +0.04425 [0.04144, 0.04706] |
| 0.95 | +0.10720 [0.10375, 0.11069] | +0.03892 [0.03675, 0.04111] | +0.05002 [0.04730, 0.05274] |
| 0.99 | +0.11073 [0.10729, 0.11412] | +0.04203 [0.03983, 0.04431] | +0.05288 [0.05021, 0.05554] |

Intervals are paired root-level percentile bootstrap 95% intervals. Across this tested range, the dynamic allocator remains ahead of both the fixed-prior comparator and the rotating pair-complete reference. The strongest relevant fixed non-adaptive reference here is the fixed-prior method; it ranks using known prior expected value and project stakes. This remains synthetic evidence and a limited misspecification sweep, not an external validity result.

The large advantage against round-robin equal split must be interpreted in light of the discrete reward structure: a project earns a terminal accuracy improvement only after both diagnostics are allocated. The preregistered equal-share rule allocates diagnostic units `[2, 2, 1, 1]`, so it completes two projects and the two partial allocations yield no parity improvement. This is the specified baseline, but it is structurally less effective than a pair-aware allocator. The fixed-prior and rotating pair-complete comparisons provide useful additional context; neither replaces the registered comparison.

## 3. Signal-weight ablation — corrected paired v3

The corrected analysis uses 2,000 common roots for all five weights `{0, 0.25, 0.5, 0.75, 1}`. Project qualities and screen observations are independently generated for the four projects within each root. The frozen weight is `w=0.5`.

| Weight | Mean normalized return | Paired difference vs w=0.5 (95% CI) |
|---:|---:|---:|
| 0.00 | 0.68596 | −0.04231 [−0.04456, −0.04007] |
| 0.25 | 0.72827 | 0.00000 [0.00000, 0.00000] |
| 0.50 | 0.72827 | 0.00000 [0.00000, 0.00000] |
| 0.75 | 0.72827 | 0.00000 [0.00000, 0.00000] |
| 1.00 | 0.72827 | 0.00000 [0.00000, 0.00000] |

In this task, every positive weight induces exactly the same selected project ranking on these roots. Therefore `w` behaves as a zero-versus-positive switch, not a smoothly tunable continuous parameter. The development-selected `w=0.5` is reproducible within this synthetic task, but these results do not establish that 0.5 is uniquely optimal or robust as a continuous calibration parameter.

## 4. Stopping-rule compute-price sensitivity — corrected paired v3

A separate set of 2,000 common H2 roots was reused across all query prices. The adaptive policy screens first and completes both diagnostics only when its posterior expected gain exceeds twice the per-query cost. Its current design has no pre-screen skip decision. The best fixed baseline is selected from query budgets `{0,1,2,3}` under the same price.

| Cost per query | Best fixed budget | Adaptive mean queries | Adaptive − best fixed net utility (95% CI) |
|---:|---:|---:|---:|
| 0.01 | 3 | 3.000 | 0.00000 [0.00000, 0.00000] |
| 0.03 | 3 | 1.958 | +0.01748 [+0.01393, +0.02086] |
| 0.06 | 3 | 1.958 | +0.04874 [+0.04472, +0.05275] |
| 0.10 | 0 | 1.958 | +0.02366 [+0.01725, +0.03024] |
| 0.15 | 0 | 1.958 | −0.07424 [−0.07890, −0.06962] |

The adaptive policy helps across the middle prices tested, is neutral when queries are cheap enough that the best fixed policy also completes all three, and loses at the highest price because the screen is still purchased even when the no-computation policy is optimal. This is a concrete limitation of the frozen stopping rule: a future method should include a pre-screen decision or a cost-aware screening VOI test. That change is not retroactively applied to confirmatory H2.

## 5. Reproducibility and seed accounting

| Analysis | Roots | Seed manifest |
|---|---:|---|
| Screen-sensitivity / allocator references | 10,000 total (2,000 per level) | `results/exploratory_seed_manifest_v1.json` |
| Corrected paired weight and compute-cost ablation | 4,000 total (2,000 allocation + 2,000 stopping) | `results/exploratory_seed_manifest_v3.json` |

The v3 seed manifest screened historical, development, confirmatory, v1 exploratory and invalidated v2 exploratory seed values; no overlaps were found. All v3 cost settings share the same 2,000 H2 roots, and all v3 weights share the same 2,000 four-project roots.

## 6. Interpretive conclusions

1. The confirmatory H3/H4 advantage is not solely an artefact of comparing against the round-robin `[2,2,1,1]` allocation: the dynamic policy also exceeds the fixed-prior allocator in the exploratory sensitivity sweep. However, the magnitude is materially smaller against the fixed-prior baseline than against round-robin equal split.
2. The positive-weight allocator scores all induce the same project ranking on the tested roots; the continuous weight value is not identified by this benchmark.
3. H2's stopping rule has a high-price failure mode because screening cannot itself be skipped.
4. These findings apply to the synthetic parity task, known stakes and tested parameter grid only. They are not evidence of real-world or broad-domain generalization.

## 7. Files

- `results/exploratory_robustness_v1.json`
- `results/exploratory_seed_manifest_v1.json`
- `results/exploratory_paired_ablation_v3.json`
- `results/exploratory_seed_manifest_v3.json`
- `confirmatory/run_exploratory_v1.py`
- `confirmatory/run_exploratory_paired_v3.py`
- `figures/fig5_allocator_sensitivity.png`
- `figures/fig6_stopping_cost_sensitivity.png`
- `figures/fig7_signal_weight_ablation.png`
- `quarantine/exploratory_paired_ablation_v2_INVALIDATED.md`
