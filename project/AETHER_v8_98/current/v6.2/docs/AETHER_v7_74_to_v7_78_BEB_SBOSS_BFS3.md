# AETHER v7.74–v7.78 — Independent BEB, SBOSS and BFS3/FSSS Reference Implementations

**Date:** 5 December 2026  
**Active branch:** `current/v6.2`  
**Parent:** v7.73  
**Classification:** development engineering and reference validation only; no confirmatory execution.

## Executive summary

This increment adds independent tabular Python implementations of three Bayesian reinforcement-learning comparator families from published algorithm descriptions:

- BEB following the state-action bonus formulation in Kolter & Ng (2009), Eq. (1).
- SBOSS following Algorithms 9–10 in Castronovo et al. (2016), including posterior mean-MDP drift detection, Dirichlet row sampling, merged action MDP and value iteration.
- BFS3/FSSS following Algorithms 6–8 in Castronovo et al. (2016), including a posterior-sampled model, C-branching FSSS, upper/lower bounds, optimistic action selection and successor expansion.

The ports are independently authored from the published descriptions. No source code was copied from either author's repository. Neither port is claimed to be bitwise or binary-equivalent to the C++ implementations.

## v7.74 — source and algorithm audit

Public source metadata was reviewed:

- Arthur Guez's `acguez/bamcp` repository README describes BAMCP and other Bayesian RL algorithms including BEB, BOSS and BFS3, and the repository page exposes an MIT license.
- Michaël Castronovo's `mcastron/BBRL` repository describes a C++ BRL benchmark library. Its README changelog records the addition of `BFS3Agent`, `SBOSSAgent` and `BEBAgent`; the repository exposes GPL-2.0 licensing.
- The BBRL 2016 paper explicitly warns that its benchmark compares implementations of algorithms, not abstract algorithms, and separates offline from online computation time.

Repository pages were accessible, but a source checkout/raw source tree was not available in this execution environment. Therefore author-code source parity and exact source configuration recovery remain `NOT_ESTABLISHED`. No code was copied; no author-binary parity is claimed.

## v7.75 — BEB-KN

Implemented the posterior-mean MDP with the state-action exploration bonus

\[
  b(s,a)=rac{eta}{1+lpha_0(s,a)},
  \qquad lpha_0(s,a)=\sum_{s'}(lpha_{s,a,s'}+n_{s,a,s'}).
\]

The agent solves the discounted posterior-mean MDP with the bonus added to expected immediate reward, chooses the greedy action, and updates only the observed transition count. Known transition reward tensors are used.

**Important source distinction:** Castronovo et al. (2016), Section 5.1.8 and Algorithm 11, describes a transition-specific bonus `beta / c_<s,a,s'>`. That is not silently treated as the Kolter–Ng Eq. (1) state-action bonus. The exact BBRL zero-count/prior-pseudocount treatment is not fully established from the paper pseudocode, so the transition-specific BBRL variant is registered as unresolved and is not claimed implemented.

## v7.76 — SBOSS

Implemented the Algorithm 9–10 structure:

1. Compute the posterior mean transition MDP.
2. Compute per-row drift `sum_y |P_t-P_last|/sigma`.
3. Rebuild on first call or when any state-action drift exceeds `delta`.
4. For each state-action row, compute `K_t = max_y sigma^2/epsilon`.
5. Sample Dirichlet transition vectors and form a merged MDP with sampled rows as expanded actions.
6. Solve the merged MDP by value iteration and project each selected expanded action to its original action label.

Explicit implementation conventions: K is rounded upward and lower-bounded at one; a per-row safety cap is configurable and reported. The cap is not a paper parameter. The mapping stores base-action labels directly rather than relying on an implicit flattened modulo index; this preserves the intended base-action projection while making the mapping auditable.

## v7.77 — BFS3/FSSS

Implemented the Algorithm 6–8 structure:

- Sample one transition model from the posterior for a planning call.
- Use C samples from the posterior mean MDP for root action backups.
- For each root successor, run K FSSS rollouts.
- Initialize C successor samples per action at a newly visited state-depth node.
- Maintain empirical upper/lower value bounds.
- Select the action with the greatest upper bound and the successor with maximum uncertainty-width times sampled frequency.

Explicit engineering controls: finite search depth and a hard FSSS node cap. The Python implementation is a bounded reference port, not the BBRL C++ binary. Full convergence or asymptotic equivalence is not claimed.

## v7.78 — shared Double-loop smoke and protocol separation

A single deterministic 100-step development smoke ran BAMCP, BEB-KN, SBOSS and BFS3 on the AETHER Double-loop true environment with the same start state and seed label. Each method retained its own algorithm-specific parameterization. The smoke records undiscounted reward and per-decision wall time.

This is not a matched-budget comparison: algorithm parameters, internal work, and statistical replication are not equalized. It is not a paper reproduction and not confirmatory evidence.

### Observed smoke

| Method | Steps | Return | Mean planning time | p95 planning time |
|---|---:|---:|---:|---:|
| BAMCP | 100 | 14 | 0.542 ms | 0.673 ms |
| BEB-KN | 100 | 26 | 6.441 ms | 6.910 ms |
| SBOSS | 100 | 29 | 5.205 ms | 9.845 ms |
| BFS3/FSSS | 100 | 19 | 1.265 ms | 1.172 ms |

These are one-seed integration diagnostics only. The p95 order statistic may be below the mean when a small fraction of planning calls are large outliers. No performance ranking is inferred.

## BBRL benchmark protocol is distinct from Guez's four fixed BAMCP domains

The 2016 BBRL study uses prior/test distributions over MDPs, accurate and inaccurate prior conditions, offline learning, and test MDPs sampled from a distribution. Its example configuration uses N=500 MDPs, gamma=0.95 and horizon T=250. It measures offline and online computation after allowing each method to run, rather than assigning every method a common hard per-decision cutoff. Its tasks include Generalised Chain, Generalised Double-Loop and Grid. This is a different benchmark protocol from the fixed Double-loop/Grid5/Grid10/Dearden Maze results in Guez et al. (2013). These two result families must not be pooled or represented as one reproduction.

The BBRL paper's parameter grids include:

- BFS3: K in {1, 500, 1250, 2500, 5000, 10000}, C in {2, 5, 10, 15}, depth in {15, 25, 50}.
- SBOSS: epsilon in {1, 1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6}; delta in {9, 7, 5, 3, 1, 1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6}.
- BEB: beta in {0.25, 0.5, 1, 1.5, 2, 2.5, 3, 4, 8, 16}.

These grids are recorded as source protocol metadata; they have not been exhaustively run.

## Validation

- New comparator reference tests: 9 passed.
- Combined focused comparator/domain/planner/source-mapping tests: 30 passed.
- Development smoke: four methods, 100 steps each, completed.
- Full test suite: not run to completion; no full-suite pass claim.

## Remaining blockers

1. Obtain the actual Guez C++ and BBRL source checkout to inspect exact model priors, sparse-support hyperprior, rollout policy and parameter defaults.
2. Reconcile BEB's state-action Eq. (1) with BBRL's transition-specific Algorithm 11 as separate named implementations.
3. Reproduce the BBRL FDM Generalised Chain / Generalised Double-Loop / Grid benchmark distributions, accurate/inaccurate cases, offline training and N=500 evaluation protocol separately.
4. Run the Guez Double-loop 1,000-step and planning-time sweeps across independent runs.
5. Recover the exact sparse prior configuration before using SBOSS/BFS3 on Grid5/Grid10/Maze.
6. Complete matched objective/workload/resource comparisons only after source parity and prior compatibility are established.

## Research gate status

No gate is promoted. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN. No confirmatory seeds, confirmatory runs, tuning campaign or manuscript work occurred.

## Preservation audit

Compared with the v7.73 ZIP: 4,011 prior files; 0 missing; 2 modified (root README and active-package README); 11 new files excluding the manifest; 0 historical/source-archive modifications. Final workspace contains 4,023 files including the preservation manifest.
