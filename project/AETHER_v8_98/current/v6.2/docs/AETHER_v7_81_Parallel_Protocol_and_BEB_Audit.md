# AETHER v7.81 — paired FDM protocol and BEB semantics audit

**Date:** 5 December 2026  
**Parent:** v7.80  
**Active branch:** `current/v6.2`

## Parallel workstreams

### A — BBRL protocol conformance

The accessible author manuscript specifies the following experiment flow: train an agent offline on the prior distribution; sample `N` MDPs from the test distribution; run one trajectory on each sampled MDP; aggregate the discounted returns; and report offline plus online computation time. The manuscript gives the truncation index

\[
T=\left\lfloor\frac{\log(\epsilon(1-\gamma)/R_{\max})}{\log\gamma}\right\rfloor,
\]

with `epsilon=0.01`, and writes the truncated return as a sum from `t=0` through `T` (inclusive). Therefore the number of reward observations is `T+1`. The paper's command-line example separately specifies `N=500`, `gamma=0.95`, and `T=250`; this example is not silently substituted for the formula-derived horizon.

The v7.81 runner adds:
- strict validation that prior and test distributions share dimensions, the known reward tensor, and initial state (only transition dynamics are unknown in the benchmark setup);
- one initialized algorithm prototype, then a fresh posterior and cleared per-episode algorithm caches for each test MDP;
- deterministic test-MDP SHA-256 fingerprints and pair IDs;
- a paired multi-agent development wrapper that refuses to proceed if test-MDP fingerprints differ;
- an explicit helper for the paper's truncation index and inclusive trajectory-step count.

**Still not protocol-complete:** the Python agents do not implement BBRL's `--offline_learning` training/artifact serialization phase. The reported offline time is an initialization proxy. Online timings are Python planning-call timings rather than author-code trajectory timing. The smoke horizon remains fixed and is not automatically replaced by the paper-derived horizon.

### B — BEB 2016 transition bonus semantics

Algorithm 11 in the accessible manuscript adds `beta / c_<s,u,y>^(t)` to each transition reward. The prose defines `c` as the number of times the transition has been observed at time `t`. This supports an observation-count interpretation; it does **not** establish that the prior Dirichlet concentration is added to `c`. The pseudocode and prose do not define what happens when `c=0`. Consequently the BBRL-specific BEB remains blocked. No epsilon, +1, prior-alpha, clipping, or skip-zero convention has been selected or coded.

The existing BEB-KN implementation remains a separate Kolter–Ng variant. It must not be relabelled as BBRL BEB.

### C — SBOSS / BFS3 implementation audit boundary

The accessible manuscript provides enough algorithm pseudocode to audit the major control flow. SBOSS recomputes the posterior mean MDP, measures transition-row drift as a sum of absolute mean changes divided by posterior standard deviations, and rebuilds when the first decision is reached or any drift exceeds `delta`. Its sample count is `max_y sigma^2/epsilon`; the merged-MDP policy is projected back with an action-index modulo operation. The Python port implements the drift/rebuild and variance-driven sampling structure, but applies explicit integer ceiling/minimum-one/sample-cap conventions and retains original action labels rather than reproducing the paper's expanded-action modulo mapping. Because the exact merged-action ordering is not established by the pseudocode alone, this remains a known implementation deviation, not a parity claim.

BFS3's pseudocode samples `C` root successors from the posterior-mean MDP and evaluates them using FSSS. FSSS initializes per-depth action/successor counts and reward sums, maintains upper/lower bounds, selects the optimistic action, and expands the successor maximizing `(U-L)N`. The Python port follows this high-level structure, with explicit node caps and one posterior-sampled transition model held fixed within each planning call. Exact author implementation parity is unverified.

The paper points to S1 for algorithm pseudocode and S2 for full benchmark distributions. The PLOS landing page confirms those supplements exist, but the direct supplementary PDF endpoints were not retrievable in this runtime. The accessible manuscript contains algorithm descriptions and Appendix B, and the public BBRL repository page confirms that BBRL is a C++ library. The source tree was not checked out or compiled in this environment.

Therefore the SBOSS and BFS3/FSSS Python ports remain independent pseudocode-derived implementations with explicit caps/conventions. v7.81 adds protocol and paired-world validation; it does not claim exact S1 supplement or C++ source parity.

## Validation

- Focused v7.79–v7.81 comparator/FDM/protocol tests: 31 passed.
- Paired development smoke: 6 task/prior suites, 3 agents per suite, 2 MDPs per agent = 36 trajectories.
- Test-MDP fingerprints matched across all agents within every suite.
- No performance interpretation is made from the short smoke trajectories.
- Full integrated test suite remains unverified.

## Explicit non-claims

- No BBRL C++ source checkout, compilation, commit pin, or binary parity.
- No BBRL offline training/agent artifact parity.
- No full N=500 reproduction.
- No S1/S2 direct supplement PDF audit; their availability is confirmed, but direct retrieval failed.
- No confirmatory seeds, tuning, gate promotion, or paper drafting.
