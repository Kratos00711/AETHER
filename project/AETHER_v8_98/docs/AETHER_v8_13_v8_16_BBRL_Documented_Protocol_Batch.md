# AETHER v8.13–v8.16 — BBRL documented protocol and benchmark reconstruction

## Scope and evidence boundary

This batch uses the peer-reviewed BBRL paper and the BBRL project wiki as surfaced through a rendered third-party wiki mirror/search index. It does **not** claim access to a commit-pinned wiki revision or the upstream C++ source tree. The official repository's source acquisition remains blocked by DNS failure in this runtime.

## v8.13 — Claim-level documentation evidence ledger

Created a claim/source ledger separating paper-level facts from wiki-mirror facts. It records the documented library scope (C++, discrete state/action), Flat Dirichlet-Multinomial model description, three-stage workflow, reward-model description, listed agents, `dds::init()` requirement and documented build profiles. Every claim carries explicit non-claims.

## v8.14 — Three-stage experiment workflow contract

Translated the wiki's classic workflow into a machine-readable plan:

1. `--offline_learning` using an agent specification and prior distribution, producing a trained-agent artifact.
2. `--new_experiment` using a test distribution, number of MDPs, simulations per MDP, discount factor and horizon limit.
3. `--run_experiment` using the experiment, trained agent, thread count, output and refresh/backup frequencies.

The plan does not emit runnable argv. In particular, the exact grammar and meaning of `--agent` in the execution stage remain unresolved pending native `--help` output or source inspection. The wiki also documents optional `.zz` compression, trajectory saving and restart from backups.

## v8.15 — Generalised Chain FAQ fixture transcription

Transcribed the FAQ's example with 5 states, 3 actions, initial state 0, a uniform Generalised Chain prior (`UGC`) and Generalised Chain test distribution (`GC`). Preserved all 15 transition-weight rows and reward-mean rows exactly as displayed. Row ordering is preserved but not assigned a semantic state/action index without source evidence. The fixture validator checks shape and exact documented values; it does not sample MDPs or run an agent.

## v8.16 — Native build admission

Recorded the Developer Guide's mutually exclusive debug, Valgrind, gprof and release profiles and the requirement to call `dds::init()` before using the `dds` namespace. Added local tool-presence diagnostics. Admission remains blocked until a commit-pinned source snapshot, CMake graph and exact license text are verified. No build command was run.

## Validation

- Focused tests are reported separately in the batch report.
- The GChain artifact is a documentation transcription, not a benchmark result.
- No native BBRL build, binary execution, output parsing, matched-budget run or parity test occurred.
- No confirmatory experiments, tuning, gate promotions or paper claims were made.

## Primary references

- Castronovo et al., *Benchmarking for Bayesian Reinforcement Learning*, PLOS ONE (2016): https://doi.org/10.1371/journal.pone.0157088
- BBRL project wiki mirror, FAQ (User Guide): https://github-wiki-see.page/m/mcastron/BBRL/wiki/FAQ-%28User-Guide%29
- BBRL project wiki mirror, Run experiments: https://github-wiki-see.page/m/mcastron/BBRL/wiki/Run-experiments
- BBRL project wiki mirror, Developer Guide: https://github-wiki-see.page/m/mcastron/BBRL/wiki/Developer-Guide
- GitHub source archive documentation: https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives
