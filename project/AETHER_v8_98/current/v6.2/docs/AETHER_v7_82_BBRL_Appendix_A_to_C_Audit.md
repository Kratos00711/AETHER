# AETHER v7.82 — BBRL Appendix A–C audit and analysis implementation

**Parent:** v7.81  
**Active branch:** `current/v6.2`  
**Date:** 5 December 2026

## Parallel workstream A — source verification

The accessible full author manuscript at the University of Liège ORBI repository contains Appendix A (algorithm pseudocode), Appendix B (formal FDM distributions), and Appendix C (paired sampled Z-test). This provides direct inspectable source text for the algorithm and statistical protocol audit. PLOS lists S1 (algorithm pseudocode), S2 (MDP distributions), and S3 (paired sampled Z-test) as supporting files, but the individual DOI PDF endpoints did not open in this runtime. We therefore cite and transcribe only the accessible author-manuscript appendices, not claim to have downloaded the separate supplement files.

Key source findings:

- Algorithms 6–8 specify BFS3/FSSS: root successors are sampled from the posterior-mean MDP; each root Q estimate averages `C` samples and calls FSSS; FSSS runs `t` rollouts; unvisited nodes sample `C` transitions per action; optimistic action selection uses `U`; successor selection maximizes `(U-L) * N`.
- Algorithms 9–10 specify SBOSS: drift is `sum_y |P_t-P_last| / sigma`; rebuild on first decision or drift greater than `delta`; sample `K_t(x,u)=max_y sigma^2/epsilon` posterior transition vectors; merge them into an MDP; solve by value iteration; project the merged action with `expanded_action_index mod |U|`.
- Algorithm 11 specifies the BBRL BEB transition bonus `beta / c_<x,u,y>^(t)` and describes `c` as the number of times that transition has been observed. The zero-count case is not specified in the accessible pseudocode; no implementation convention is invented here.
- Appendix B confirms the GC, GDL and Grid FDM tensors already encoded in v7.79. Grid state mapping is `n(i,j)=5(i-1)+j`; the goal state `(5,5)` is unreachable because the two goal-adjacent actions reset to `(1,1)` with reward 10.
- Appendix C defines a one-sided paired comparison on the same `N` MDPs, with `H0: mu_d=0`, `H_alpha: mu_d>0`, and a 95% critical value of 1.645. It says the normal approximation is used for `N>=30`.

## Parallel workstream B — SBOSS action mapping correction

The prior v7.74 SBOSS port retained the source base-action label for each sampled transition vector. That does not implement Algorithm 10. v7.82 adds `SBOSSExpandedActionReferenceAgentV782`, which creates a state-local merged action ID in the action-major/sample-major concatenation order and applies the literal modulo projection after value iteration.

Still explicit deviations:

- sample count uses `ceil(max variance / epsilon)`, minimum one;
- sample cap remains an engineering guard;
- the manuscript pseudocode does not specify merged-action ordering beyond the nested loops, so the implementation's loop order is recorded;
- no author C++ source build or binary parity is claimed.

The previous v7.74 class is preserved unchanged. The v7.82 runner dispatches separately to the old SBOSS port (`sboss_v781`) or the corrected modulo-projection port (`sboss_v782`), enabling paired development comparison under common sampled MDP fingerprints.

## Parallel workstream C — paired sampled Z analysis

Added `paired_sampled_z_test()` for paired scores from the same ordered MDP set. The v7.82 runner also exposes `compare_paired_agent_runs_v782()`, which refuses to calculate the test unless both runs carry identical ordered MDP fingerprints. It computes per-MDP differences, the mean difference, population variance (denominator `N` as printed in Appendix C), standard deviation, one-sided Z statistic, and the 1.645 threshold.

Source-text ambiguity: Appendix C labels `1/N * sum((d_i - mean)^2)` as the standard deviation, but mathematically that expression is the population variance. The implementation preserves the printed denominator and labels the result as variance, then takes its square root to obtain `sigma_d` for the printed Z formula. This transparent correction is not silently presented as exact reproduction of an internally inconsistent notation. The implementation requires at least 30 pairs, matching the paper's stated normal-approximation condition, and only supports alpha 0.05 because that is the published threshold.

This is a statistical-method implementation check only. No confirmatory or benchmark performance dataset has been analyzed.

## Validation and boundaries

- Focused tests cover modulo projection, expanded action provenance, paired-vector integrity, `N>=30`, variance/standard-deviation handling, one-sided decision threshold, and invalid inputs.
- A six-suite development smoke (GC/GDL/Grid × accurate/inaccurate) now includes BEB-KN, SBOSS v7.81, SBOSS v7.82 and BFS3; this is 48 short trajectories with paired test-MDP fingerprints.
- The separate source PDF endpoints for S1/S2/S3 remain inaccessible from this runtime; Appendix A–C of the full author manuscript is accessible and has been inspected.
- BBRL C++ source has not been checked out or compiled; no commit SHA is pinned.
- No BBRL offline-training artifact parity, N=500 benchmark reproduction, confirmatory seed execution, tuning, gate promotion, or paper drafting.
- Existing v7.81 and historical files remain unchanged; this checkpoint adds versioned v7.82 files only.
