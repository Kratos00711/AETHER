# AETHER Track B — Preregistration v2 (DRAFT / NOT FROZEN)

**Status:** draft only. This file is not an authorization to run confirmatory experiments. G1 is failed, G3 is not passed, G4 is incomplete, G5 is not passed, and G0 definitions have AI-only review with no independent expert sign-off.

## 1. Scope and status
Track B tests computation stopping and shared allocation in stateful Arena-Deep. All currently available results are development diagnostics. No confirmatory outcomes exist.

## 2. Estimands and reference convention
Use exact Bayes-adaptive DP on tractable instances. On larger instances, any high-budget planner value is reference-relative and must be independently evaluated. Computation randomness is averaged over. EVPI and R_comp are reported separately; CRR is diagnostic only and NA when the denominator is zero. The decomposition and its applicability to posterior-sampled action selection require independent expert review before freeze.

## 3. Testbed
Stateful Arena-Deep v2: Beta-Bernoulli contexts; `probe`, `invest`, `harvest`; explicit horizon, costs, stakes, rewards, priors. Existing development agents/roots are not confirmatory. Final confirmatory cells remain unset because G1 failed.

## 4. Hypotheses (provisional; margins fixed in gate specification where present)
- TB-H1: estimator validity on exact instances; tolerance remains to be finalized from development error curves.
- TB-H2: stopping rule is non-inferior to the best fixed-budget baseline within a predeclared normalized-regret margin while using fewer simulations.
- TB-H3: global allocator improves normalized aggregate regret over equal split at equal simulations for N >= N_min; direction is lower regret.
- TB-H4: TB-H3 holds at equal end-to-end time; direction is lower regret.
- TB-H5: component associations are secondary and require fixed or explicitly sign-agnostic analysis.
- TB-H6: external benchmark replication only if feasibility is established; currently omitted.

## 5. Primary family and multiplicity
TB-H2, TB-H3, TB-H4 are the intended primary family with Holm correction. TB-H1 and G1 are validity gates; TB-H5 exploratory/secondary. This family is not active because prerequisites have failed.

## 6. Baselines and tuning
B1, depth-d expectimax, fixed-budget methods, equal split, oracle diagnostic. BMPS, dynamic VOC, canonical IDS, and independent BAMCP are excluded until faithful implementations and correctness checks exist. See `docs/baseline_fidelity.md` and `docs/tuning_audit.md`.

## 7. Sample size and power
Not frozen. The available 32-root normal-approximation calculation is preliminary and does not account for Holm or final end-to-end design. A new simulation-based power analysis is required after G1/G3/G4 redesigns.

## 8. Seeds and CRN
No confirmatory seed manifest is created. Development roots and all prior/retired roots remain excluded from future confirmatory manifests. CRN on/off ablation is required and must be implemented in the final runner.

## 9. Chunking and interruption
Future runner must be chunked, checkpointed, and ledger-backed. If interrupted before any chunk output is written or inspected, resume with the same seeds. If any outcome was inspected, retire that chunk and replace only from a predeclared reserve block. No silent replay.

## 10. Reporting
Report every registered outcome, including failures. Distinguish confirmatory, exploratory, and diagnostic results. No novelty/generalization claims beyond tested settings.

## 11. Exploratory analyses
MCTS/PUCT redesigns, alternative heterogeneity designs, external benchmark feasibility, and post-hoc component associations are exploratory until frozen.

## 12. Deviation policy
Any change to hypotheses, margins, methods, sample sizes, seed handling, or analysis after freeze requires a dated amendment, explicit disclosure, and retirement/replacement rules as appropriate. No confirmatory study may begin until G1 necessity and G3 headroom gates are resolved, G4/G5 pass, and G6 integrity checks pass.
