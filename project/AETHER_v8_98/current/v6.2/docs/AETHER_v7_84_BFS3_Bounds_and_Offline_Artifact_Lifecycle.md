# AETHER v7.84 — BFS3 bound semantics and offline-artifact lifecycle adapter

**Parent:** v7.83  
**Active branch:** `current/v6.2`  
**Date:** 5 December 2026

## 1. BFS3/FSSS source audit and correction

The accessible BBRL author manuscript, Appendix A, Algorithms 6–8, was reopened and inspected for this checkpoint. Algorithm 8 says that when a newly sampled successor is not yet visited at depth `d+1`, its upper and lower bounds are initialized to `Vmax` and `Vmin`. The pseudocode does not initialize these bounds using a finite remaining-horizon geometric sum.

The v7.83 port had used a depth-dependent finite-horizon bound initializer. That was not supported by the inspected pseudocode. v7.84 therefore introduces a separately versioned implementation, `BFS3FSSSVmaxVminAgentV784`, which initializes unseen child bounds using global reward-derived discounted bounds:

- `Vmin = Rmin / (1 - gamma)`
- `Vmax = Rmax / (1 - gamma)`

The manuscript names `Vmin` and `Vmax` but the inspected algorithm block does not itself spell out these formulas. Their use as infinite-horizon reward bounds is an explicit mathematical implementation convention, not a claim that the paper prints those formulas verbatim. v7.83 remains unchanged for paired diagnostics.

The implementation retains the v7.83 structural choices: independent FSSS invocation per root successor sample, `K` rollouts per FSSS call, shared bounds keyed by `(depth,state)` within one FSSS invocation, `C` successor samples per action at a newly visited node, and optimistic successor selection by uncertainty width times sample count. The node cap remains an engineering guard.

## 2. Paired development smoke

Added `bayes_rl_fdm_bfs3_protocol_v784.py` and `run_bfs3_parallel_smoke_v784.py`. The six smoke suites compare v7.83 and v7.84 on identical ordered test-MDP fingerprints across GC/GDL/Grid and accurate/inaccurate prior cases. The run contains 2 MDPs per suite, 24 trajectories total, and horizon 6.

This is a tiny development integration check only. It is not a performance ranking, confirmatory test, or reproduction of the BBRL paper's benchmark protocol.

## 3. SBOSS source audit carried forward

The v7.82 SBOSS implementation was rechecked against Appendix A, Algorithms 9–10:

- The drift trigger is a maximum over state-action rows of the sum over successor states of absolute mean-transition change divided by the posterior standard deviation.
- The transition-vector sample count is the maximum over successors of the ceiling of posterior transition variance divided by epsilon.
- Algorithm 10 explicitly projects the selected merged action index modulo the number of base actions.

The existing v7.82 implementation reflects those mathematical structures, while retaining explicit practical conventions: at least one sample per state-action row, a configured sample cap, action-major merged-action construction, and deterministic tie handling in value iteration. The exact author implementation's merged-action container ordering and stochastic/deterministic policy selection remain unverified because the C++ source is not checked out and pinned. No parity claim is made.

## 4. Offline artifact lifecycle adapter

Added `bayes_rl_offline_artifact_v784.py`, a safe JSON-only development adapter with:

1. validated JSON payload export and SHA-256 checksum;
2. schema and algorithm-ID validation on load;
3. explicit `UNINITIALIZED -> EXPORTED -> LOADED -> ONLINE_STARTED` lifecycle states;
4. corruption, non-finite-number and wrong-algorithm rejection.

This adapter demonstrates the separation between prior-based offline preparation, an artifact boundary, and subsequent online loading. It does **not** implement BBRL's actual algorithm-specific offline training, native agent file format, or author timing instrumentation. The paper's CLI workflow documents an `offline_learning` command that creates an agent file and stores offline training time, then a `run_experiment` command that consumes that agent file; exact native behavior still requires source-level inspection.

## 5. Validation

- 21 focused tests passed across v7.84, v7.83 BFS3 and v7.82 SBOSS analysis.
- Six paired smoke suites completed; ordered MDP fingerprints matched.
- The artifact round-trip, checksum rejection, algorithm mismatch, non-finite payload rejection and lifecycle transition guards passed.
- Full integrated suite not rerun in this checkpoint; the prior v7.83 full-suite attempt timed out at approximately 57% and remains unverified.

## 6. Remaining blockers and research boundaries

- BBRL C++ source checkout and exact commit SHA are still unavailable in the workspace; no native parity.
- `Vmin/Vmax` formulas are explicit implementation conventions derived from bounded discounted rewards; exact author source initialization still needs checking.
- SBOSS native merged-action ordering and policy sampling semantics remain unverified.
- BBRL native offline learning, serialized agent lifecycle and timing parity remain unimplemented.
- BEB transition-specific zero-count semantics remain unresolved.
- No confirmatory experiment, N=500 benchmark, tuning campaign, gate promotion or manuscript claim is authorized or performed.

## Source

Castronovo et al., *Benchmarking for Bayesian Reinforcement Learning*, Appendix A Algorithms 6–11 and BBRL CLI workflow, accessible author manuscript: <https://orbi.uliege.be/bitstream/2268/185881/1/BBRL.pdf>.
