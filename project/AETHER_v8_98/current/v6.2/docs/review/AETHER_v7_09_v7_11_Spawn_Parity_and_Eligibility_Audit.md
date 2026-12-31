# AETHER v7.09–v7.11 — Spawn Parity, DQN Worker, and Comparator Eligibility Audit

**Date:** 2026-12-04  
**Active branch:** `current/v6.2`  
**Base:** corrected v7.08.1 archive with historical Track A Git metadata restored  
**Classification:** software/infrastructure verification only; not confirmatory evidence

## Executive summary

This batch closes the previously open direct-versus-spawn parity checks for the registered comparator families. Spawn parity is now tested for Bayesian bandit, VOC, BMPS, BAMCP Arena, BAMCP Chain, generic finite-horizon UCT, Exact DP, and the explicit DQN implementation variant on CPU. The v7.09 DQN worker receives a serializable configuration specification and constructs the live PyTorch agent inside the child process; no live agent object is passed through the spawn boundary.

The full test suite completed at the main v7.11 batch revision: **545 passed, 4 warnings, in 123.42 seconds**. After that run, one additional DQN worker-spec validation test and finite-cost/path guards were added; the final focused spawn suite then passed **13/13**. A full rerun and a partitioned rerun after this last small hardening change hit the execution limit, so the final 546-test revision is not claimed as fully verified. This resolves the earlier timeout at the preceding v7.11 revision, but the final micro-revision remains full-suite-unverified. It does not establish scientific baseline equivalence, matched-resource parity across methods, or GPU DQN parity.

## v7.09 — Family-specific spawn parity

Added `tests/test_spawn_family_parity_v709.py` covering direct-versus-spawn output and native-work-counter equivalence for:

- VOC static Gaussian-tree episode;
- BMPS multi-stage protocol;
- BAMCP Arena search;
- BAMCP delayed Chain search;
- generic finite-horizon UCT search;
- explicit DQN CPU lifecycle.

Bandit and Exact DP retain their existing v7.06 direct-versus-spawn parity tests. The family registry therefore has individual parity coverage for all seven registered family labels; BAMCP coverage includes both Arena and Chain variants.

## v7.10 — Serializable DQN CPU worker

Added `src/aether_v6/dqn_spawn_worker_v709.py`:

- `DQNWorkerSpec` carries a plain configuration dictionary, algorithm seed, training/test budgets, evaluation seed, CPU device declaration, and optional checkpoint paths.
- `run_dqn_spawn_worker` constructs `DQNConfig` and `BernoulliMetaDQN` inside the spawned process.
- The worker then invokes the existing measured DQN lifecycle, preserving setup/checkpoint-load, training, held-out test, and logging/checkpoint-save phases.
- GPU devices are rejected explicitly; no GPU/CUDA spawn semantics are claimed.
- Registry label `dqn` now points to the serializable worker rather than the live-agent pipeline, preventing an unsupported live-agent object from being treated as the worker interface.

CPU direct-versus-spawn lifecycle output and native counters match on the tested fixture. A separate checkpoint load/train/evaluate/save test confirms setup and logging phase accounting and durable output-file creation.

## v7.11 — Regression, full-suite diagnosis, and eligibility matrix

### Full suite

The earlier collection failure was caused by invoking pytest with `PYTHONPATH=src` while two tests import the top-level `experiments` package. Correct invocation is `PYTHONPATH=src:.`.

- Full run at the main batch revision: **545 passed, 4 warnings, 123.42 seconds**.
- Final hardening added one DQN worker-spec validation test; focused spawn/isolation suite after this change: **13 passed**.
- Final collection: 546 tests. The complete 546-test revision and an attempted partition rerun did not complete within the execution limit; therefore the final micro-revision is full-suite NOT VERIFIED.
- Warnings: one existing sklearn Gaussian-process convergence warning and three legacy POSIX-fork multithreaded-process deprecation warnings.
- The three fork warnings arise only in legacy wrapper tests; the new family worker uses `spawn`.

### Comparator family execution and evidence matrix

| Family / variant | Spawn parity | Native unit retained | What the adapter measures | Important qualification |
|---|---|---|---|---|
| Bayesian bandit | Verified (existing v7.06 test) | Method-specific bandit unit | One decision episode | Greedy/Thompson/KG/IDS/V-IDS remain distinct methods and units |
| VOC | Verified v7.09 | `voc_leaf_computations` | Static/dynamic Gaussian-tree VOC episode | MC/quadrature and stopping-rule variants remain explicit |
| BMPS | Verified v7.09 | `bmps_posterior_arm_draws` | BO proposal, training, shortlist validation, held-out test | `selection_budget_mode` interpretation remains an explicit variant; paper wording ambiguity is not resolved |
| BAMCP Arena | Verified v7.09 | `bamcp_root_simulations` | Root-sampled Arena search call | Search call is not a held-out environment episode |
| BAMCP Chain | Verified v7.09 | `bamcp_root_simulations` | Root-sampled delayed-commitment Chain search call | Search call is not a held-out environment episode |
| Generic UCT | Verified v7.09 | `finite_horizon_uct_simulations` | Finite-horizon MDP search call | Not a canonical reproduction of continuous-observation Gaussian metareasoning UCT/VOC |
| Exact DP | Verified (existing v7.06 test) | `exact_dp_memoized_states` | One exact solver call | Memoized states are not environment episodes or inference actions |
| DQN explicit variant | Verified v7.10 CPU | `dqn_inference_decisions`; training steps separate | Training plus held-out evaluation and optional checkpoint I/O | Explicit implementation variant, not author-code reproduction; GPU parity unverified |

**Eligibility interpretation:** spawn parity establishes that the tested adapter output and native counters survive the process boundary. It does not mean the methods are mutually comparable on a single scalar work budget. Native units are heterogeneous and must not be added, ranked, or normalized into a common “computation count” without a separately justified cost model. Search-call adapters (BAMCP/UCT), exact solver calls, decision episodes (bandit/VOC), BMPS protocol evaluations, and DQN training/evaluation have different estimands and lifecycle coverage.

A future matched-method comparison must separately specify: common decision objective and evaluation worlds; held-out episode semantics; seed blocks; method-specific native work caps; complete lifecycle phases; CPU/RSS/GPU measurement scope; hardware/software identity; and treatment of setup, tuning, checkpoint I/O, validation and scoring. Missing or incommensurate fields make a comparison ineligible rather than zero-cost.

## Preservation audit

Base archive: `AETHER_Full_Integrated_Workspace_v7_08_1_Historical_Git_Restored_2026-12-04.zip`.

- Historical Track A `.git` directory is present and retained.
- Git repository identity resolves successfully; `git log -1` returns the historical P9 integration commit.
- `git fsck --full --no-reflogs` completes; unreachable objects are retained and are not pruned.
- The corrected v7.08.1 archive's paths are checked against the new archive. Generated `__pycache__`, `.pytest_cache`, and `.pyc` files created by validation are excluded from the release archive; no source, data, document, evidence, Git metadata, or other base paths may be omitted.
- The new workspace and package manifests are generated from the release tree and independently re-read after ZIP creation.

## Validation

- New spawn family parity tests: 7 passed before the final validation-only addition.
- Final spawn/isolation focused suite: **13 passed**.
- Combined family, isolation, and comparator regression set: 66 passed before the final validation-only addition.
- Full integrated test suite at the main batch revision: **545 passed, 4 warnings, 123.42 seconds**; final 546-test micro-revision NOT VERIFIED end-to-end.
- `compileall` for `src`, `tests`, and `experiments`: passed.
- AST parse of all Python source/test/experiment files: recorded in checkpoint validation output.
- JSON parsing and ZIP CRC integrity: recorded in checkpoint validation output.
- Workspace path-superset and historical Git checks: recorded in preservation manifest/report.

## Limitations and non-claims

- No GPU DQN spawn or CUDA determinism claim.
- No process-tree resource parity claim merely from algorithm-output parity.
- No universal common native-work scalar across families.
- No canonical author-code reproduction claim for DQN or generic UCT.
- BMPS shortlist budget ambiguity remains.
- No benchmark-scale or confirmatory experiments, no new confirmatory seeds, no tuning campaign, and no gate promotion.
- G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
