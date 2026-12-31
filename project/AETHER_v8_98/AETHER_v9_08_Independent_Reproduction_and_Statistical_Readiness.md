# AETHER v9.08 — Independent Reproduction and Statistical Readiness

**Parent:** v9.07  
**Active branch:** `current/v6.2`  
**Status:** 500-MDP scope resolved from the reference Lua configuration; native 500-MDP infrastructure smoke passed; comparator confirmatory runs remain pending.

## Executive outcome

The v9.07 admission gate was too conservative about the allocation scope. The article's Section 4 defines an experiment as a set of `N` MDPs. The exact BBRL 2.0 reference Lua files `experiments_accurate.lua` and `experiments_inaccurate.lua` set `N = 500` separately for GC, GDL, and Grid. The v8.94 reconstruction independently records 500 MDPs per experiment, one trajectory per MDP, gamma 0.95, and horizon 250. Therefore, the correct operational interpretation is **500 MDPs per condition/experiment**, not 500 total across the complete matrix.

The numeric 500 is attributed to the checked-in reference configuration and v8.94 reconstruction, not to a claim that the article prose itself prints the number 500. v9.08 supersedes the unresolved-allocation-scope blocker in v9.07 while preserving the history of why the gate was blocked.

## 16 meaningful tasks completed

1. Reopened the original BBRL article and verified the Section 4 definition of an experiment as `N` sampled MDPs.
2. Reopened the exact `experiments_accurate.lua` reference configuration.
3. Reopened the exact `experiments_inaccurate.lua` reference configuration.
4. Verified `N = 500` for GC, GDL, and Grid in both prior configurations.
5. Reconciled the source configuration with the v8.94 paper-protocol reconstruction.
6. Corrected the allocation scope to 500 MDPs per condition.
7. Derived the 12-condition matrix: 3 benchmarks × 2 algorithms × 2 prior conditions.
8. Recorded 6,000 condition-level MDP trajectories across 12 conditions and 1,500 unique test MDPs across three shared environment test sets.
9. Generated a fresh native GC 500-MDP experiment file with explicit seed and `--safe_simulations` at experiment creation.
10. Generated fresh native GDL and Grid 500-MDP experiment files with the same controlled settings.
11. Decompressed and parsed all three experiment files; all passed MDP count, one-simulation-per-MDP, gamma, horizon, safe-simulation, and trailing-byte checks.
12. Ran an isolated native RandomAgent GC 500-MDP pipeline as infrastructure smoke validation.
13. Parsed the 500-MDP RandomAgent result: 500 MDPs, 500 reward vectors, 250 rewards per vector, gamma 0.95, horizon 250, safe simulations true, zero trailing bytes.
14. Implemented discounted-return reconstruction and paired-return summary utilities.
15. Implemented explicitly labelled paired-normal sensitivity and Holm multiple-testing adjustment utilities.
16. Preserved the S3 paired-Z notation ambiguity and added regression coverage rather than silently choosing an interpretation.

## Allocation arithmetic

- Benchmarks: GC, GDL, Grid.
- Algorithms: BEBAgent, BFS3Agent.
- Prior conditions: accurate, inaccurate.
- Conditions: 3 × 2 × 2 = **12**.
- MDPs per condition: **500**.
- Condition-level trajectories: **6,000**.
- Unique shared test sets: **3** (one per benchmark), or **1,500 unique test MDPs**.
- Within each algorithm/benchmark accurate-vs-inaccurate prior pair, the exact same serialized test experiment is hash-bound and reused.

The matrix remains `PLANNED_NOT_EXECUTED`; creating the test experiments does not mean BEB/BFS3 confirmatory conditions have run.

## Native 500-MDP validation

Three fresh experiment files were generated using the preserved native BBRL binaries. Each was created with `--n_mdps 500`, `--n_simulations_per_mdp 1`, `--discount_factor 0.95`, `--horizon_limit 250`, and `--safe_simulations` at the `--new_experiment` stage. All were decompressed and parsed successfully.

A separate RandomAgent GC smoke run exercised offline learning, agent decompression, experiment execution, result decompression, and parser admission. Result checks passed:

- 500 MDPs and 500 reward vectors;
- each reward vector has 250 entries;
- gamma 0.95 and horizon 250;
- `safe_simulations=true`;
- zero trailing bytes.

The descriptive RandomAgent mean discounted return is retained in the JSON evidence as a pipeline diagnostic only. It is **not** compared with BEB/BFS3 pilot means and is not scientific comparator evidence.

## Statistical implementation and S3 limitation

The new statistics module supports discounted trajectory returns, paired differences, sample SD/SE, the paper's approximate `mean ± 2·SD/√N` interval, a separately labelled normal-approximation sensitivity calculation, and Holm adjustment.

**S3 remains unresolved.** The supplement's displayed dispersion expression is a mean squared deviation (variance), but the surrounding prose describes the quantity as an estimate of the standard deviation `σ_d`; the displayed test statistic then divides by `σ_d`. The missing/ambiguous square-root relationship cannot be silently repaired. In addition, the one-sided alternative `μ_d > 0` depends on the ordering of algorithms A and B. The new normal-approximation calculation is labelled sensitivity-only and is not represented as exact S3 reproduction. Final inferential claims remain blocked until the S3 interpretation and direction are formally specified.

## GAP-06 preserved

The checked-in original Lua workflow places `--safe_simulations` at the run stage, but native BBRL consumes that flag when creating the experiment. v9.08 controlled experiment artifacts pass the flag at creation and verify serialized `safe_simulations=true`. These are corrected controlled reruns, not byte-identical historical script runs. The historical discrepancy remains recorded as GAP-06.

## Validation

- New v9.08 statistics + matrix tests: 25 passed.
- Native experiment artifact checks: 3/3 passed.
- Confirmatory matrix artifact-binding tests: 8 passed.
- Native RandomAgent 500-MDP result checks: 7/7 passed.
- BEB/BFS3 12-condition matrix: constructed and artifact-bound; not executed.
- S3 exact reproduction: still blocked by notation ambiguity.
- Focused BBRL/FDM/resource regression: 527 passed, 910 deselected.
- `compileall`: passed.
- Full 500-MDP BEB/BFS3 confirmatory benchmark: **not yet run**.

## Next actions

v9.09 should focus on robustness/sensitivity and, subject to a separately approved execution gate, begin controlled BEB/BFS3 confirmatory runs. The matrix must retain paired test-set identity within each prior pair, and results must not be pooled across conditions before parsing and provenance admission.


## Operational note

The first RandomAgent agent-decompression attempt was made before its isolated `data/agents` destination directory existed and the native decompressor exited with zlib error `-5`. The required directory was then created; offline learning and agent decompression were rerun successfully, followed by the successful 500-MDP run and result decompression. The failed attempt is retained in the logs and was not treated as scientific output.
