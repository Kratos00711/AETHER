# AETHER v9.01 — Reproducible BBRL Condition Orchestration

**Classification:** implementation and synthetic-command validation; not a benchmark result and not a paper reproduction.

## 16-task batch

1. Audited the checked-in BBRL-DDS command-line manual for `--offline_learning` semantics.
2. Audited the manual's `--run_experiment` arguments and optional flags.
3. Audited BBRL-zlib decompression syntax (`--decompress <file>.zz`).
4. Added typed/validated offline-learning argv construction for registered agent families.
5. Added exact BFS3 parameter validation (`K`, `C`, `D`).
6. Added exact BEB parameter validation (`beta`).
7. Added compressed-agent decompression argv construction with suffix handling.
8. Added experiment-run argv construction, explicit thread count, and documented safe-simulation flag.
9. Added deterministic randomized condition ordering from a recorded order seed.
10. Added condition-ID uniqueness validation.
11. Added stable master-seed-derived offline and run seed ledger with separate streams.
12. Added total-condition wall-clock deadline accounting.
13. Added per-phase remaining-budget recalculation to prevent reusing a stale total-budget allowance.
14. Added fail-closed handling for empty phase plans, timeout, failed phases, and incomplete condition sequences.
15. Added persistent condition-plan summary with order, seeds, elapsed time, and analysis-admission status.
16. Added 16 focused tests for command builders, validation, reproducibility, seed separation, execution, timeout rejection, and summary persistence.

## Source-grounded CLI findings

The upstream BBRL-DDS manual lists `--offline_learning`, `--seed`, `--agent`, `--mdp_distribution`, `--mdp_distribution_file`, `--compress_output`, and `--output`. For `BFS3Agent`, it lists `--K`, `--C`, and optional `--D`; for `BEBAgent`, `--beta`. The `--run_experiment` section lists `--experiment --experiment_file`, `--agent --agent_file`, `--n_threads`, `--output`, refresh and backup frequencies, plus optional `--compress_output`. The pilot runner used `--safe_simulations` during run execution; the known GAP-06 discrepancy about experiment-creation metadata remains explicitly open.

The BBRL-zlib manual documents `--decompress <file>.zz`. This version constructs the documented command but does not claim a successful full native pipeline run.

## Validation

- New v9.01 test file: **16 passed**.
- Focused regression selection: **382 passed, 910 deselected**.
- No comparative BEB-vs-BFS3 outcomes generated.
- No 500-MDP paper protocol executed.
- No upstream BBRL source or binary modified.

## Limitations and blockers preserved

- v8.96 BEB and v8.97 BFS3 are descriptive pilots with unmatched settings/budgets; they are not a fair head-to-head comparison.
- v9.01 condition execution orchestration is tested with synthetic child commands; actual end-to-end native four-stage execution remains pending.
- OS-exact per-run memory high-water accounting remains unavailable in the shared cgroup environment; sampled RSS remains a distinct measurement.
- S3 statistical notation ambiguity, F6 formula-generation incompleteness, and GAP-06 safe-simulation metadata discrepancy remain unresolved.
- No full paper reproduction claim.

## Branch and evidence preservation

`current/v6.2` remains the active development branch. Frozen P0–P11 and Track A evidence remain unchanged. Original BBRL source, main article, and supplements S1–S3 remain integrated.
