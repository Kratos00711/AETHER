# AETHER v9.06 — Fair Computational Accounting

**Branch:** `current/v6.2`  
**Status:** Completed as a source audit and measurement-contract release.  
**Scientific decision:** External resource comparison is supportable with explicit measurement caveats; a compute-normalized BEB-vs-BFS3 comparison is **not admitted** because the audited native implementations do not expose a shared work counter.

## 1. Native source audit

The original BBRL source was inspected without modification. The audit covers `BFS3Agent.cpp`, `Guez/planners/mcp/bfs3/bfs3.cpp`, `BEBAgent.cpp`, `Guez/planners/beb/beb.cpp`, and `Guez/planners/MDPutils.cpp`. Exact source hashes and relevant line excerpts are preserved in `external_evidence/BBRL/compute_accounting_v906/V9_06_NATIVE_COUNTER_SOURCE_AUDIT.json`.

### BFS3 structure

`BFS3Agent::reset` maps the user parameters to planner parameters using `N = max(1, int(K/C))`, while passing `C` and `D` directly. In `BFS3::SelectAction`, each action samples `C` next states. `FSSS` performs `N` rollouts, and `FSSSRollout` terminates recursion at depth `D`. Bellman backups occur during expansion and after recursive rollout calls. These source-level loop parameters permit a configured structural bound, but do not constitute observed counts of executed backups, model operations, or transitions.

For the earlier smoke configuration K=1, C=2, D=15, N is 1. With `A` actions, the configured rollout-depth upper bound per decision is `A*C*N*D`. This is explicitly labeled a source-derived structural bound, not measured work.

### BEB structure

`BEBAgent::reset` passes beta into `BEB::PARAMS::b`. `BEB::SelectAction` calls `MDPutils::valueIteration`. The audited value-iteration implementation loops until the squared difference between successive value vectors is no greater than epsilon squared. The convergence iteration count is data-dependent. The audited BEB/BFS3 planner code does not export a shared aggregate count with matching semantics.

## 2. Measurement contract

Report separately:

- wall-clock elapsed seconds;
- process-tree CPU seconds, with the sampler method identified;
- sampled process-tree RSS peak in bytes, sample count, and sampling method;
- episodes and decisions, where available, to provide clearly labeled per-episode/per-decision descriptive rates;
- algorithm-specific configuration and source-derived structural descriptors;
- exact input/output hashes.

Do not describe wall time, CPU time, RSS, BFS3 rollout bounds, or BEB value-iteration convergence as a common count of algorithmic work. Sampled RSS is a polling-based process-tree sum, not an OS-exact high-water mark. CPU values are method-dependent process-tree measurements, not hardware-independent operation counts.

## 3. Admission decision

The new `bbrl_compute_accounting_v906.py` validates measurement records and only admits compute-normalized comparison when every compared record provides a native counter with the same counter name and scope. Otherwise it emits `REJECTED_NO_SHARED_NATIVE_WORK_COUNTER`. Current BBRL BEB/BFS3 records therefore remain eligible for descriptive external resource reporting but not compute-normalized claims.

## 4. v9.06 tasks completed

1. Reopened the exact v9.05 continuation state and preserved the active branch.
2. Located and hashed the original BFS3 agent adapter.
3. Audited BFS3 K/C/D-to-planner parameter mapping.
4. Audited BFS3 transition-sampling loops.
5. Audited BFS3 FSSS rollout-count semantics.
6. Audited BFS3 depth termination and recursion.
7. Audited BFS3 Bellman-backup call sites.
8. Located and hashed the original BEB agent adapter.
9. Audited BEB beta mapping and value-iteration entry point.
10. Audited the value-iteration convergence condition and its data-dependent iteration count.
11. Recorded the absence of a shared exported native work counter in the audited source.
12. Implemented strict wall/CPU/RSS measurement-record validation.
13. Implemented per-episode/per-decision descriptive normalization without inventing missing denominators.
14. Implemented source-derived BFS3 structural bounds with explicit non-measured labeling.
15. Implemented fail-closed compute-comparison admission requiring matching native counter name and scope.
16. Added regression tests for invalid measurements, missing counters, scope mismatch, and structural bounds.
17. Generated a machine-readable source audit with exact source-file SHA-256 hashes.
18. Preserved the original upstream BBRL source unchanged.

## 5. Validation

- New v9.06 tests: **22 passed**.
- Focused BBRL/resource regression: **485 passed, 908 deselected**.
- Python compile check: passed.
- No native algorithm code was modified and no new performance claim was generated.

## 6. Limitations and next step

A shared native work counter has not been added to upstream code. Instrumenting the algorithms would require a separately versioned, instrumented build, with careful definitions for counted operations and validation that instrumentation overhead does not bias the comparison. That is a potential future research task, not something this release silently assumes.

Next version v9.07 freezes the confirmatory execution protocol and validates the experiment matrix before launching bounded runs. Full 500-MDP confirmatory execution remains pending; do not infer its completion from smoke tests or source audits.
