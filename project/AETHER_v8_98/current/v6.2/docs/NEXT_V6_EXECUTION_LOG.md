
## v6.31 — budget-matched frozen-policy / UCT diagnostic

Added exact-budget frozen-policy training with balanced-random and policy-disagreement allocations. Each candidate receives B direct noisy arm observations for frozen training or B persistent UCT simulations, followed by 512 held-out policy rollouts on disjoint streams. Exact policy regret and rollout-mean bias are separately recorded. The policy-disagreement heuristic often improves on balanced random in correlated Gaussian conditions; UCT-extracted policy has larger regret in those conditions at exploration=0.5, but uses a LEFT fallback for unvisited states and incurs extra tree computation. This is matched on terminal observation/simulation count only, not wall-clock or total operations. Eight worlds/condition are development scale. Do not claim frozen policy superiority or UCT failure. G4 remains OPEN / NOT PASSED. Next: better UCT policy extraction/fallback accounting, compute-cost ledger, broader worlds and exploration tuning on a separate split.


## v6.34 — independent-seed replication of frozen exploration settings (2026-12-02)

Copied v6.33 tuning-selected exploration coefficients unchanged and evaluated them on a fresh seed range with 24 independent latent environments per condition. Also evaluated the full three-value grid without using fresh outcomes to modify the frozen choices. The v6.33-selected value was not the lowest fresh-split grid mean in any of four depth/reward-model conditions. This is a small development-scale warning about parameter-ranking instability, not a confirmatory generalization claim. Added a cost ledger for rollout samples, actual UCT simulations, terminal bypasses, node counts, fallback fraction and wall time. Targeted regression tests: 16 passed; compileall passed. Full integrated suite NOT VERIFIED. G4 remains OPEN / NOT PASSED; no confirmatory seeds. Next: predeclare a larger development variance-decomposition design and preserve v6.34 settings/results without post-hoc retuning.


## v6.39 — Coverage-aware robust association audit

Reanalysed v6.38 policy maps and candidate diagnostics. Added coverage/fallback separation, Pearson/Spearman/Kendall association sensitivity, state-key-length disagreement analysis, and 5,000 world-cluster bootstrap draws. Critical limitation: serialized policy maps include fallback actions and v6.38 lacks per-state visited masks; actual visit coverage is available only in aggregate. Thus visited-only disagreement cannot be recovered. 19 targeted tests passed; full integrated suite NOT VERIFIED. No retuning or confirmatory seeds; G4 remains OPEN / NOT PASSED. Next: v6.40 source instrumentation for per-state visit masks/counts.

## v6.90 — BMPS protocol provenance and accounting audit (2026-12-04)

Audited the budget-separated BMPS protocol and v6.69 instrumentation. Found that the instrumentation did not bind the protocol seed to the execution context or verify the generated held-out test seed manifest; premature integer coercion could weaken declared-budget validation; and episode computation counters were silently coerced. Fixed these gaps and clarified that tuning time is residual orchestration rather than a pure GP timer. Focused suite: 54 passed, one existing sklearn GP convergence warning. BMPS integration through the v6.80 common pipeline remains incomplete; the dedicated wrapper retains a module-global patching/serial-use limitation. Full suite NOT RUN / NOT VERIFIED. No benchmark-scale or confirmatory run, tuning campaign, or gate promotion. See `docs/review/AETHER_v6_90_BMPS_Protocol_Provenance_Audit.md`.

## v6.91 — BMPS hook-based full-pipeline integration (2026-12-04)

Replaced BMPS protocol global-patching instrumentation with injected episode and phase hooks. Exposed actual tuning/GP proposal, training, shortlist validation and held-out test boundaries; added a BMPS full-protocol adapter using the v6.80 `PipelineRecorder`; and enabled post-call counter extraction so native work counts come from completed execution. New tests cover phase presence/count attribution, provenance mismatch, no global mutation and concurrent independent calls. Selected BMPS/resource/pipeline/bandit/VOC/BAMCP/UCT suite: 80 passed, one existing sklearn GP convergence warning. Compileall passed; AST 173 Python files and JSON 1,263 files parsed. Full integrated suite NOT RUN / NOT VERIFIED; prior isolated resource-harness timeout remains NOT VERIFIED. No benchmark-scale/confirmatory run, tuning campaign, or gate promotion. BMPS remains development-level integration; shortlist budget ambiguity and unmeasured peak RSS/GPU remain. See `docs/review/AETHER_v6_91_BMPS_Hook_Based_Pipeline_Integration.md`.

## v6.92–v6.93 — Exact-DP and DQN audit/integration batch (2026-12-04)

Audited the exact Bernoulli metalevel DP's horizon/state-count contract and added an optional fail-closed memoized-state cap, plus cache hit/miss diagnostics and a truthful single-solver-call comparator adapter. Integrated the explicit DQN variant's actual training and held-out evaluation calls as separate phases. Training environment steps and held-out inference decisions remain distinct units; no scalarized native-work total is reported. Hardened DQN config/evaluation validation and isolated constructor initialization from the caller's global CPU PyTorch RNG. Selected suite: 167 passed, one existing sklearn GP convergence warning. Compileall passed; AST 175 files and JSON 1,265 files parsed without errors. Full suite NOT RUN / NOT VERIFIED; prior isolated resource-harness timeout remains NOT VERIFIED. Exact-DP horizon-25 feasibility remains unmeasured; DQN is not author-code reproduction; model setup/checkpoint serialization and peak RSS/GPU remain outside measured phases. No benchmark-scale/confirmatory runs, tuning campaign, or gate promotion. See `docs/review/AETHER_v6_92_v6_93_ExactDP_DQN_Audit_and_Pipeline_Integration.md`.


## 2026-12-04 — v6.94–v6.96 Exact-DP and DQN continuation batch

Exact DP: repaired the recursive state cap so active recursion frames reserve capacity before expansion; added independent brute-force oracle tests; exposed the root optimal action (arm index or STOP); rejected boolean state/cost inputs. DQN: replaced weights-only checkpoints with schema-v2 resumable state (optimizer, replay, RNG, counters, loss history and in-flight episode); added strict compatibility/content validation and per-call training-step accounting. A split CPU training run (13 + checkpoint/restore + 24 steps) matched the uninterrupted 37-step run at model/replay/counter level. Selected regression suite: 164 passed, one existing sklearn GP convergence warning; compileall passed; AST 176 files and JSON 1,266 files parsed. Full integrated suite NOT RUN / NOT VERIFIED; prior isolated resource-harness timeout remains NOT VERIFIED. Exact-DP horizon-25 feasibility, atomic disk checkpointing, CUDA/GPU bitwise continuation and process-tree resource parity remain unestablished. No benchmark-scale/confirmatory runs, no tuning campaign and no gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN. See `current/v6.2/docs/review/AETHER_v6_94_v6_96_ExactDP_DQN_Continuation_Audit.md`.


## v6.97 — DQN atomic disk checkpointing (2026-12-04)

Added same-directory temporary-file persistence, fsync, atomic replacement, best-effort directory fsync, cleanup on failure, trusted-file restore with explicit device map location, and strict post-load validation. CPU disk round-trip plus continuation matched the uninterrupted fixture. Simulated write failure preserved the previous destination artifact. This does not establish cross-device/GPU bitwise determinism or include checkpoint I/O in comparator timing.

## v6.98 — isolated resource harness hardening (2026-12-04)

Timeout and sample interval now reject NaN and infinity. The targeted isolated-harness module passed all 8 tests, including timeout and descendant process-group cleanup. The earlier long combined-suite timeout is not proven resolved; full suite remains NOT VERIFIED. Direct-child CPU, sampled process-tree RSS, direct-child RSS fallback and sampled NVML GPU allocations retain distinct documented semantics.

## v6.99 — measurement-provenance parity enforcement (2026-12-04)

ResourceRecord now stores CPU/RSS/GPU measurement-method provenance. The isolated measurement adapter fills these values, and matched-comparison preflight fails closed when requested resource fields lack provenance or mix different scopes. Broad selected regression suite: 138 passed; isolated harness module: 8 passed; compileall passed; AST 176 Python files and JSON 1,266 files parsed. Full integrated suite NOT RUN / NOT VERIFIED. No confirmatory seeds, benchmark-scale runs, tuning campaign or gate promotion. See `docs/review/AETHER_v6_97_v6_99_DQN_Persistence_and_Resource_Fairness.md`.

## v7.00–v7.02 (2026-12-04) — Isolated execution and resource fairness
- Added sampled process-tree CPU accounting with explicit provenance and direct-child fallback.
- Added sequential isolated lifecycle runner with per-phase records and independent end-to-end wall measurement.
- Added regression coverage; selected disjoint suites: 109 passed.
- Full integrated suite remains unverified; no confirmatory experiments or gate promotions.


## v7.03–v7.05 — isolated comparator wrapper and DQN checkpoint lifecycle (2026-12-04)

Added a POSIX-fork `run_isolated_comparator` wrapper around a complete existing adapter callable. It validates returned `ResourceRecord` identity against the `ExecutionContext`, preserves method-native counts and phase timings, and replaces end-to-end wall with outer process wall while attaching sampled process-tree CPU/RSS/GPU methods. Worker exceptions and timeouts fail closed without returning a completed record. DQN lifecycle now optionally measures checkpoint restore in setup and checkpoint save in logging. New wrapper tests: 3 passed; DQN checkpoint I/O lifecycle test passed. Selected comparator/resource suites: 113 passed; disjoint full-suite partition 3: 133 passed. Full-suite partitions 1, 2 and 4 each timed out at 180 seconds; NOT VERIFIED. Fork generated Python's multithreaded-process deprecation warning. This is a reusable whole-adapter wrapper, not a completed per-family migration; bandit, VOC, BMPS, BAMCP/UCT and Exact-DP still require individual wrapper integration and direct-vs-isolated parity fixtures. No confirmatory runs, benchmark-scale runs, tuning campaign or gate promotion. See `docs/review/AETHER_v7_03_v7_05_Isolated_Comparator_and_DQN_Lifecycle_Audit.md`.


## v7.06–v7.08 — Spawn-safe family isolation (2026-12-04)

Added an import-path worker using multiprocessing `spawn`, avoiding inherited parent thread pools/CUDA contexts through `fork`. Registered seven adapter families: bandit, VOC, BMPS, BAMCP, UCT, Exact DP and DQN. Direct-vs-spawn output/native-counter parity is verified for bandit and Exact DP only; the other registered families remain pending individual parity fixtures. Combined selected suites: 87 passed; Python compileall passed; AST 181 files and JSON 1,268 files parsed. Full suite remains NOT VERIFIED and the earlier timeout remains unresolved. Legacy fork wrapper still emits Python 3.13 multithreaded-process warnings. No confirmatory runs, benchmark-scale runs, tuning campaign or gate promotion. See `current/v6.2/docs/review/AETHER_v7_06_v7_08_Spawn_Safe_Family_Isolation_Audit.md`.
