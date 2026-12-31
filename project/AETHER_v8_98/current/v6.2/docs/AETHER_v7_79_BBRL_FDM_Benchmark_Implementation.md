# AETHER v7.79 — Canonical BBRL FDM benchmark distributions

**Date:** 5 December 2026  
**Active branch:** `current/v6.2`  
**Parent:** v7.78  
**Classification:** development engineering / benchmark-definition validation only

## Executive summary

This increment implements the three Flat Dirichlet-Multinomial (FDM) benchmark distributions defined in Appendix B of Castronovo et al. (2016):

- Generalised Chain (GC): 5 states, 3 actions.
- Generalised Double-Loop (GDL): 9 states, 2 actions.
- Grid: 25 states, 4 actions.

The implementation records the paper's structured transition concentration tensors and deterministic reward tensors, samples independent Dirichlet transition rows while preserving zero-probability support, and exposes accurate/inaccurate prior pairs.

The inaccurate prior is the paper's uniform FDM prior: every transition concentration is one. The test-MDP distribution remains the structured benchmark distribution. The accurate prior is identical to the structured test distribution.

## Source-grounded specification

Primary source: Castronovo, Ernst, Couëtoux & Fonteneau (2016), *Benchmarking for Bayesian Reinforcement Learning*, PLOS ONE 11(6), e0157088, DOI: `10.1371/journal.pone.0157088`.

- Section 5.2 defines FDM distributions and the accurate/inaccurate prior cases.
- Appendix B.1 gives the GC concentration vectors and rewards.
- Appendix B.2 gives the GDL concentration vectors and rewards.
- Appendix B.3 gives the Grid state indexing, transition support, reset behavior and rewards.

The paper specifies that the inaccurate prior is uniform with every transition concentration equal to one. For Grid, the goal cell (5,5) is not reachable: transitions from (4,5) moving down and (5,4) moving right return directly to (1,1) and deliver reward 10.

State/action indices are converted from the paper's one-based notation to zero-based Python indices. Grid action order is `(up, down, left, right)`.

## Implementation

New module: `src/aether_v6/bayes_rl_fdm_benchmarks_v779.py`

- `FDMDistribution`: immutable shape/support validation, metadata and deterministic Dirichlet model sampling.
- `generalised_chain()`
- `generalised_double_loop()`
- `grid_distribution()`
- `inaccurate_uniform_prior(task)`
- `benchmark_pair(name, prior_case)`: returns `(prior_distribution, test_distribution)`.

Zero concentration entries remain impossible outcomes during sampling; they are not replaced by small positive pseudo-counts. Rewards are transition-dependent and remain fixed across prior/test distributions, consistent with the paper's assumption that only transition matrices differ between MDPs in one task distribution.

## Protocol boundary

The paper's illustrative configuration uses `N=500` test MDPs, `gamma=0.95`, and `T=250` for the experiment configuration. It separates offline learning on a prior distribution from evaluation on test MDPs. It records offline and trajectory-level online computation times; the paper explicitly does not impose one common computation budget on all methods.

This increment implements benchmark distribution definitions and model sampling only. It does **not** yet implement:
- BBRL's complete offline-learning protocol for each agent;
- the full N=500 evaluation;
- all original parameter grids;
- the author C++ implementation or binary parity;
- any confirmatory experiment or seed family.

The exact FDM definitions are now available for controlled development and independent cross-checking. No BBRL results are claimed reproduced.

## Validation

- v7.79 FDM tests: 10 passed.
- Combined v7.78 comparator + v7.79 FDM tests: 19 passed.
- Experiment-launch inventory regression: 2 passed after repairing its stale hard-coded expectation of 33 scripts; the current workspace contains 38 top-level experiment scripts. The regenerated report remains bounded static analysis only and does not establish runtime execution.
- Python AST validation: 292 files, zero errors. JSON validation: 1,321 files, zero errors.
- Full integrated suite attempted for 300 seconds; it timed out at approximately 56% without a failure observed before timeout. It remains NOT VERIFIED.
- Covered exact dimensions, all nonempty Dirichlet rows, GC/GDL concentration and reward tensors, Grid reset edges and unreachable goal, accurate/inaccurate prior construction, deterministic sampling, zero-support preservation and invalid-input rejection.
- No benchmark experiment was run.

## Source access and license boundary

Public repository metadata identifies `mcastron/BBRL` as the software associated with the paper. The execution environment could not resolve GitHub during a direct `git ls-remote` attempt, so no source checkout or commit SHA was recovered. The independent implementation above is transcribed from the open paper's formal Appendix B; no BBRL source code was copied. The BBRL repository is GPL-2.0 according to the previously inspected public repository metadata; any later source-derived reuse must preserve its license obligations.

## Research gates and preservation

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

No confirmatory seeds, confirmatory runs, tuning campaign, gate promotion or manuscript drafting. Historical P0–P11, Track A, Track B v4 and prior v6/v7 evidence remain unchanged.
