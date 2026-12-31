# AETHER v8.17–v8.20 — BBRL paper protocol formalization

**Scope:** documentation-grounded formalization of Castronovo et al. (2016), *Benchmarking for Bayesian Reinforcement Learning*, PLOS ONE 11(6), e0157088. DOI: https://doi.org/10.1371/journal.pone.0157088.

## v8.17 — model and estimand

The paper models an MDP as \(M=(X,U,f,\rho_M,p_{M,0},\gamma)\), with finite state/action spaces, unknown transition function \(f(x,u,x')\), deterministic bounded transition reward, initial-state distribution, and discount factor. The prior and test distributions are distributions over candidate MDPs. “Accurate” means equality of prior and test distributions; “inaccurate” means they differ. The library paper describes Flat Dirichlet-Multinomial distributions parameterized by state/action spaces, transition weights and reward function.

This formalization does not infer native file layout, transition-weight flattening order, class names or C++ semantics.

## v8.18 — finite-sample evaluation

The paper protocol is: (1) train offline on the prior, (2) draw \(N\) MDPs from the test distribution, (3) sample one trajectory on each MDP, (4) truncate after horizon \(T\), and (5) average the MDP-level returns. The trajectory return is \(G_T=\sum_{t=0}^{T-1}\gamma^t r_t\). The empirical estimator is \(\hat R=N^{-1}\sum_i G_T^{(i)}\).

For a conservative absolute reward bound \(|r_t|\le R_{abs}\), the omitted infinite discounted tail is bounded by \(R_{abs}\gamma^T/(1-\gamma)\) for \(0\le\gamma<1\). This bound is an explicit mathematical derivation for validation; it is not presented as a recovered transcription of the paper's OCR-rendered equation. The paper uses \(\epsilon=0.01\). The exact displayed confidence-interval equation and S3 paired sampled Z-test details remain to be checked against the typeset supplement before implementing inferential reporting.

## v8.19 — computation-time interpretation

The paper distinguishes offline time (before interaction) from online decision time. It considers offline-only, average-online, and combined offline/online characterizations. Crucially, the paper runs parameterized agents to completion and analyzes elapsed computation time afterward; it does not give every agent a common hard computation budget. A post-hoc runtime filter is therefore not equivalent to a hard deadline. The paper also notes that precise per-decision timing may be difficult and reports trajectory-level computation time in result files.

AETHER's phase-aware wall-clock, CPU, RSS and GPU accounting are additional instrumentation, not historical BBRL metrics.

## v8.20 — integrated audit and unresolved work

The integrated audit preserves these distinctions and explicitly blocks unsupported implementation assumptions. Next source-dependent tasks are: inspect S2 for complete benchmark distribution parameters; inspect S3 for paired test details; acquire commit-pinned upstream C++ source; and compare the paper/wiki workflow against native parser and serialization behavior.

## Source access and research status

The primary paper was accessible. The upstream GitHub commit endpoints still fail DNS resolution in this runtime. No source archive was downloaded, no C++ build or execution occurred, and no native parity is claimed. No experiment, tuning campaign, confirmatory run, paper drafting, or gate promotion was performed.

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
