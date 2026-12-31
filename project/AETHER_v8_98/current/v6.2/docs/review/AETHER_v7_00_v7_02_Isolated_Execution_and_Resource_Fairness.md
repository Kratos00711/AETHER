# AETHER v7.00–v7.02 — Isolated Execution and Resource-Fairness Infrastructure

**Date:** 4 December 2026  
**Active branch:** `current/v6.2`  
**Base:** v6.99  
**Classification:** engineering/development infrastructure; not confirmatory evidence.

## v7.00 — sampled process-tree CPU accounting

Extended `ProcessTreeSampler` to sample cumulative user+system CPU time for the worker process tree using psutil. CPU observations are keyed by `(PID, creation_time)` and cumulative values are retained at their maximum so a descendant that exits between polls is not discarded after its last observation. The resulting method is explicitly labelled `psutil_sampled_process_tree_cpu`. If psutil is unavailable or no process CPU observation is obtained, the harness falls back to the existing `RUSAGE_CHILDREN` direct-child CPU metric and retains its explicit `rusage_direct_child_cpu` label.

This is sampled cumulative process-tree CPU, not kernel-exact accounting: short-lived descendants between samples may be missed; worker startup/orchestration overhead is included; detached descendants are outside the guarantee. No claim of exact process-tree CPU parity is made.

## v7.01 — sequential isolated lifecycle runner

Added `src/aether_v6/isolated_lifecycle_v700.py` with `run_isolated_lifecycle`. It executes an ordered mapping of phase commands in fresh isolated workers, records per-phase resources and returns an aggregate `ResourceRecord`. Whole-pipeline wall time is measured independently around orchestration; phase durations are not used to infer end-to-end wall time. Failed phases raise and do not return a completed aggregate. The runner does not infer test episodes, native work units, or equivalence from command names.

This is a common execution primitive for comparator adapters to adopt. It does **not** mean every existing algorithm adapter has already been moved into subprocess isolation. Existing in-process adapters remain development adapters until migrated and validated individually.

## v7.02 — regression, provenance and synchronization

Added tests for process-tree CPU provenance, phase ordering, lifecycle aggregate timing, test-episode identity preservation, unknown phases and failed-phase fail-closed behaviour. Existing timeout and descendant-cleanup tests remain in the selected suite.

### Validation

- Isolated harness + resource sampling + new lifecycle runner: **27 passed**.
- Comparator pipeline, assembly, bandit, VOC, BAMCP/UCT, BMPS, Exact-DP/DQN and resource-accounting suites: **82 passed**.
- Total selected executions: **109 passed** (27 + 82; no overlap between these two groups).
- Full integrated suite attempted with `PYTHONPATH=src:.`; collection succeeded, but execution timed out after 180 seconds at approximately 40% progress. Full suite remains **NOT VERIFIED**.
- Process-tree CPU measurement is sampled, includes worker overhead, and may miss short-lived descendants; it is not OS-exact.
- End-to-end isolated execution is available as a reusable runner but has not yet been adopted by every comparator family.
- No benchmark-scale, confirmatory, publication-confirmatory or tuning campaign was run.

### Scientific boundary

No scientific result, baseline ranking, matched-budget claim, or gate status is changed by this infrastructure work. The runner only supports a more controlled future execution boundary. A comparison is not publication-ready merely because resource records have matching provenance; matched decision objectives, canonical baseline fidelity, identical evaluation worlds/seeds, and valid resource caps still require separate evidence.

### Gates

Unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
