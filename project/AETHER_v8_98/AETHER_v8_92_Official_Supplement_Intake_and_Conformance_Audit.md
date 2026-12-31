# AETHER v8.92 — Official BBRL Supplement Intake & Conformance Audit

Date: 2026-12-05  
Active development line: `current/v6.2`  
Parent checkpoint: v8.91  
Status: all three official supplementary PDFs received, preserved, hashed, and audited against the existing AETHER benchmark/statistical implementations.

## 1. Supplement intake and integrity

| Supplement | Official title | Pages | Bytes | SHA-256 |
|---|---|---:|---:|---|
| S1 | Pseudo-code of the algorithms | 9 | 243,202 | `aeded04c2f2d1307910b88d5be23f01ba23992520f2ab96b4e601a1c477ab186` |
| S2 | MDP distributions in detail | 3 | 194,410 | `fe4f677aadcbaf2beec51a2ca13e1a071071e696d6a445238ead428e4878f10b` |
| S3 | Paired sampled Z-test | 2 | 201,456 | `6dcf214c4ccf7fcd7c916bf376ef19dec465a83f7f79ebd02b5709d30a40c5a8` |

All three files are the PLOS supplementary records for *Benchmarking for Bayesian Reinforcement Learning* (Castronovo et al., 2016). The earlier uploaded 25-page article remains separately preserved as the main paper. The three supplements are no longer an open evidence dependency.

## 2. S1 — algorithm pseudocode intake

S1 contains Algorithms 1–11:
1. ε-Greedy
2. Soft-max
3. OPPS-DS
4–5. BAMCP (search/simulation and rollout)
6. BFS3
7–8. FSSS
9–10. SBOSS
11. BEB

The document is preserved as the primary algorithm-pseudocode evidence. It confirms the distinction between BFS3's `C`-controlled sampling / FSSS expansion and SBOSS's posterior-transition resampling and update threshold `δ`. The uploaded native source parser audit independently confirms BFS3 reads `--K`, `--C`, optional `--D`, while SBOSS reads `--epsilon` and `--delta`.

Scope boundary: receipt and inspection of S1 does not, by itself, prove that every algorithm has been reproduced end-to-end from the native C++ release. Existing AETHER independent reference implementations and tests remain separate implementation evidence; native full empirical reproduction remains open.

## 3. S2 — benchmark distribution conformance

The existing canonical FDM definitions were checked against S2's formal descriptions:

- **Generalised Chain (GC):** 5 states, 3 actions. Each action at a state shares the state-specific transition-concentration vector. Reward is 2.0 for transitions to state 1, 10.0 for transitions to state 5, and 0 otherwise.
- **Generalised Double-Loop (GDL):** 9 states, 2 actions. The supplement's state-specific concentration rows are represented in the existing fixture; reward 1.0 is assigned on state 5 to state 1 and reward 2.0 on state 9 to state 1, with other transitions receiving 0.
- **Grid:** 5×5 mapped to 25 states using `n(i,j)=5(i−1)+j`; action order is up/down/left/right. Out-of-grid moves and failed moves stay in place. The two special goal-adjacent transitions, (4,5) down and (5,4) right, reset to (1,1) and yield reward 10. State (5,5) is not entered through those goal edges.

The canonical fixture `src/aether_v6/bayes_rl_fdm_benchmarks_v779.py` encodes these structures. Existing tests check dimensions, concentration rows, rewards, reset edges, zero support, accurate-prior identity, and uniform inaccurate-prior construction. The focused FDM/Bayesian-RL suite was rerun for this checkpoint (see test result below).

## 4. S3 — paired sampled Z-test: source-faithful interpretation

S3 defines a paired comparison: both agents are evaluated on the same N sampled MDPs; differences are `R_A(M_i) − R_B(M_i)`. It states `N ≥ 30`, tests `H0: μ_d = 0` against the one-sided alternative `Hα: μ_d > 0`, and uses `Z = x̄_d / (σ_d / √N)`. At 95% confidence it gives the one-sided critical value `Zα = 1.645`.

**Important source ambiguity retained, not silently repaired:** the printed expression for `s̄_d` is the mean squared deviation (a variance-like quantity), but the prose calls it an estimate of the standard deviation `σ_d`. The displayed expression does not visibly apply a square root. AETHER's v8.89 historical-Z audit therefore continues to report separate branches:
- literal printed quantity used as `σ_d`;
- square root of the printed mean-squared-deviation expression;
- conventional unbiased sample standard deviation.

The implementation also joins observations by MDP identity, rejects duplicate/mismatched sample IDs and invalid scores, withholds inference below the source's `N ≥ 30` condition, and labels non-rejection as failure to demonstrate `A > B`, **not** as equivalence. S3's one-sided test is not an equivalence test.

## 5. Validation and reproducibility status

- Supplement file existence and SHA-256: PASS.
- S2 GC/GDL/Grid fixture mapping: existing focused tests cover the stated structural details.
- S3 ambiguity preservation and paired-ID safeguards: existing v8.89 historical-Z tests cover the separate dispersion branches and fail-closed conditions.
- Focused regression command: `python -m pytest -q tests -k 'bbrl or fdm'`.
- Focused regression result: **335 passed, 910 deselected in 8.87s**. A new intake regression test verifies all three supplement files against their recorded byte counts and SHA-256 hashes. This checkpoint does not claim a full native BBRL benchmark reproduction. The v8.91 native build required a documented C++11 compatibility shim in a disposable CMake copy; the unmodified modern-default build failed on legacy dynamic exception specifications. No empirical benchmark outputs are being promoted as reproduced results.

## 6. Evidence disposition and next gates

Closed:
- Official S1, S2, and S3 supplement intake.
- SHA-256 provenance records for all three supplements.
- S2 benchmark-definition cross-check against existing FDM fixtures.
- S3 statistical ambiguity and interpretation retained explicitly.

Still open:
- Cryptographic linkage of the uploaded BBRL source archive to the exact release commit.
- Full native empirical benchmark reproduction with protocol-matched settings and raw outputs.
- Independent end-to-end reproduction and comparison against the canonical baselines.

Historical P0–P11 and Track A evidence remain preserved. Active development remains `current/v6.2`.
