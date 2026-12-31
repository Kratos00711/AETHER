# AETHER v7.85 — BBRL source provenance and explicit BFS3 bounds

**Parent:** v7.84  
**Active branch:** `current/v6.2`  
**Date:** 5 December 2026

## 1. Original BBRL repository identified; source checkout still blocked

The original author repository has now been identified as <https://github.com/mcastron/BBRL>. Its public repository page describes BBRL as a C++ open-source Bayesian-RL comparison library, shows the `master` branch and 104 commits, and its release history states that version 1.3 added `BFS3Agent`, `SBOSSAgent`, and `BEBAgent`.

The source tree itself could not be downloaded or inspected in this execution environment. GitHub folder navigation and codeload retrieval were inaccessible through web retrieval, and `git clone` failed because the execution container could not resolve `github.com`. Consequently:

- no exact HEAD commit SHA is recorded;
- no native C++ source file has been inspected;
- no C++ build or execution has been performed;
- no native parity claim is made.

This is a meaningful provenance improvement (the correct repository is identified), but not source-level conformance evidence. The machine-readable acquisition record is `diagnostics/bbrl_source_acquisition_v785.json`.

## 2. BFS3 Vmin/Vmax semantics: remove the silent reward-derived assumption

The BBRL manuscript's Appendix A Algorithm 8 names `Vmin` and `Vmax` as the initial lower and upper bounds for newly encountered successor states, but the pseudocode does not specify their numerical derivation. Separately, Guez, Silver and Dayan's Bayesian-RL study reports tuning `Vmax` by domain and fixing `Vmin=0` for its BFS3 experiments. This is evidence that these are algorithm configuration choices in at least one published BFS3 evaluation, not a universal formula derived automatically from reward extrema.

Therefore v7.85 introduces `BFS3FSSSExplicitBoundsAgentV785`, which requires caller-supplied finite `v_min` and `v_max`, checks `v_min <= v_max`, and uses those exact constants for unseen-child initialization. The v7.84 reward-derived convention remains preserved in its original versioned module for side-by-side comparison. The v7.85 development smoke uses `Vmin=0`, `Vmax=20` as an explicit smoke configuration only; it is not a tuned or canonical setting.

The new implementation preserves the v7.84 Python tree mechanics and is still a pseudocode port. It does not resolve the exact BBRL C++ initialization or parameter defaults.

## 3. Paired development smoke

Added `bayes_rl_fdm_bfs3_protocol_v785.py` and `run_bfs3_parallel_smoke_v785.py`. The smoke compares v7.84 reward-derived bounds with v7.85 explicit bounds over the same ordered sampled test-MDP fingerprints:

- GC, GDL and Grid;
- accurate and inaccurate prior cases;
- 2 test MDPs per suite;
- horizon 6;
- 6 suites and 24 trajectories across the two implementations.

All paired fingerprints matched. This is a small development integration/sensitivity smoke only. No performance ranking, statistical claim, confirmatory run, tuning campaign or gate promotion was performed.

## 4. Source-level audit status

| Area | Current evidence | Status |
|---|---|---|
| BFS3 | Author pseudocode; explicit bounds now configurable; original C++ repository identified but not checked out | Python pseudocode port only; C++ parity blocked |
| SBOSS | Algorithms 9–10 in author manuscript; v7.82 implementation audit | Formula-level review only; native merged-action ordering and policy selection unresolved |
| BEB | Algorithm 11 in author manuscript; separate BEB-KN implementation | Transition-count/prior semantics and zero-count handling unresolved |
| Offline artifact lifecycle | Paper CLI workflow describes offline agent-file creation and later experiment consumption | JSON development adapter only; native serializer, algorithm-specific training and timing unverified |

## 5. Validation

- Focused tests across v7.85, v7.84, v7.83, v7.82 and v7.81: 28 passed.
- Six paired v7.84/v7.85 smoke suites completed; all ordered test-MDP fingerprints matched.
- Full Bayesian-RL test module and repository static checks are recorded in `CURRENT_STATUS_v7_85.md` after execution.

## 6. Research boundaries and gates

No confirmatory experiments, N=500 reproduction, tuning campaign, gate promotion or manuscript drafting were performed. G0 remains OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## Sources

- Castronovo et al., *Benchmarking for Bayesian Reinforcement Learning*, author manuscript: <https://orbi.uliege.be/bitstream/2268/185881/1/BBRL.pdf>.
- Original BBRL repository: <https://github.com/mcastron/BBRL>.
- Guez, Silver and Dayan, *Efficient Bayes-Adaptive Reinforcement Learning using Sample-Based Search*, for published BFS3 bound-setting practice: <https://www.gatsby.ucl.ac.uk/~aguez/files/guez_jair2013.pdf>.
