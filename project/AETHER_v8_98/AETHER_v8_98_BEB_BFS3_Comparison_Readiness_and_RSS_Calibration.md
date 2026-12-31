# AETHER v8.98 — BEB/BFS3 Comparison Readiness and RSS Sampler Calibration

**Date:** 2026-12-05  
**Parent:** v8.97  
**Active development line:** `current/v6.2`  
**Scope:** source-level measurement audit and instrumentation calibration only; no new comparative performance experiment.

## 1. Executive result

The v8.98 audit establishes a defensible boundary for the next BEB-vs-BFS3 experiment:

- BBRL records offline learning time in `Agent::learnOffline` and stores it as `offlineTime`.
- BBRL records experiment execution time in `IExperiment` and exports an average online time normalized by MDP count; the exporter subsequently reports mean online time per decision by dividing by horizon `T`.
- The inspected BEB and BFS3 implementation paths do not expose a shared, method-neutral native count of planning simulations, node expansions, Bellman backups, or equivalent primitive work.
- BFS3 source shows its FSSS planning loop and rollout-depth limit, but those code-level operations cannot be treated as a directly comparable BEB work counter.
- The RSS sampler detected a controlled sustained 128 MiB child-process allocation with 100 samples at a nominal 25 ms polling interval. The observed process-tree sum peak was 221.36 MiB. This is a calibration observation, not an OS high-water mark.

**Decision:** do not compare the existing v8.96 BEB and v8.97 BFS3 pilot means as a fair head-to-head result. Proceed to a pre-registered, wall-clock-budgeted paired design only after its cap enforcement and timing semantics are validated.

## 2. Native timing and counter audit

### 2.1 Timing fields actually present

| Quantity | Source path / behavior | Interpretation | Limitation |
|---|---|---|---|
| Offline learning time | `DDS/src/Agent/Agent.cpp`, `Agent::learnOffline` wraps `learnOffline_aux` with `utils::Chrono` and stores `offlineTime` | Native offline phase duration | Does not count primitive planning operations |
| Experiment elapsed time | `IExperiment/src/IExperiment.tpp`, experiment execution accumulates `timeElapsed` | Native experiment execution duration | Includes the experiment's execution work, not a method-neutral operation count |
| Exported online time | `Xport/src/xport.h`, `loadExperiment` computes `getTimeElapsed()/getNbOfMDPs()` | Mean elapsed time per MDP | Exporter then divides by horizon `T` for mean online time per decision; preserve exact normalization when using this field |
| Process wall time | External runner / process sampler | End-to-end subprocess wall duration | Includes process startup, serialization, and other wrapper costs unless phase-isolated |
| Sampled CPU / RSS | `resource_sampling_v670.py` | Sampled process-tree CPU and RSS | Sampling-based; RSS sum may double-count shared pages; not an exact high-water mark |

The `Chrono` time values are printed with `ms` in `main.cpp`. Any report should retain the native unit and separately label externally measured wall time in seconds; do not mix these without explicit conversion.

### 2.2 Method-specific computation counters

- **BFS3:** `BFS3::FSSS` iterates `Params.N` times, copies planning counts, and invokes `FSSSRollout`; the rollout stops at `Params.D`, expands nodes as needed, chooses an optimistic path, and performs Bellman backups. This is an implementation-level loop description, not a full observed counter record.
- **BEB:** `BEBAgent::reset` constructs the BEB planner with `beta`; action selection delegates to `beb->SelectAction`, and online updates delegate to `beb->Update`. The inspected wrapper does not export a count of internal sampled transitions, tree nodes, or backups.
- **Cross-method conclusion:** no shared native primitive counter was found in the inspected interfaces. Do not fabricate a common “number of computations” by equating BFS3 rollouts with BEB samples or updates. If instrumentation is later added, it must be method-specific, source-patched, separately validated, and excluded from claims of native unmodified execution.

## 3. RSS sampler calibration

Calibration script: `current/v6.2/external_evidence/resource_sampler_v898/calibrate_rss_sampler_v898.py`  
Result: `current/v6.2/external_evidence/resource_sampler_v898/V8_98_RSS_CALIBRATION.json`

| Calibration property | Observed / configured value |
|---|---:|
| Child allocation | 128 MiB, touched once per 4 KiB page |
| Hold interval | 1.5 s |
| Nominal polling interval | 25 ms |
| Samples | 100 |
| Child return code | 0 |
| Observed process-tree sampled RSS peak | 232,116,224 bytes (221.36 MiB) |
| Observed sampled process-tree CPU | 1.48 s |
| Total calibration elapsed | 2.589 s |

The process-tree sum includes the Python parent and child. It is expected to exceed the child allocation because it includes parent memory and can count shared resident pages in more than one process. This run shows detection of a sustained allocation; it does not quantify missed transient peaks, establish a universal sampling error bound, or replace OS-level `ru_maxrss`/cgroup high-water measurements.

### Measurement policy going forward

1. Keep the field name and method label explicit: `peak_sampled_process_tree_rss_bytes` / `psutil_sampled_process_tree_sum`.
2. Record poll interval, sample count, process identity, process-tree membership policy, and sampler availability for every phase.
3. Treat missing measurement as unavailable (`null`), never zero.
4. For any scaled run, add an OS/cgroup high-water measurement when available and report it separately from sampled RSS.
5. Retain per-phase measurements (offline learning, agent loading/decompression, experiment run, result parsing); do not sum phase peaks and call that a single process high-water mark.

## 4. Proposed fair BEB-vs-BFS3 comparison protocol (design, not yet executed)

### 4.1 Pairing and fixed environment

- Use the same serialized test MDP bytes for BEB and BFS3 within each benchmark/prior condition.
- Use identical benchmark, prior condition, horizon, discount factor, number of test MDPs, thread count, random-seed schedule, and result parser.
- Keep accurate and inaccurate prior comparisons paired within each benchmark; do not change test MDP bytes between prior arms.
- Run methods in a randomized or counterbalanced order to reduce systematic machine-load/order effects.
- Preserve all raw commands, stdout/stderr, input hashes, binary hashes, and parsed results.

### 4.2 Budget matching

Parameter equality is not meaningful across different algorithms. A fair resource comparison should use a predeclared **external wall-clock budget per decision** (and a separate offline-learning budget), with the same cap for both methods. Record native offline time and native experiment time as secondary measures. Enforce caps at the process/decision harness boundary; do not claim a per-decision cap unless the runner can actually interrupt or bound individual decisions.

Before any result run, verify from a deliberately short test that:

- the time cap is enforced at the intended granularity;
- process-group timeout cleanup works;
- partial/interrupted result files are rejected;
- cap-hit status is distinguished from normal completion;
- both methods receive the same measured budget definition.

If the available BBRL executable cannot enforce a per-decision wall cap without modifying the algorithm loop, the comparison must instead use a clearly labelled **whole-experiment wall budget** or report uncapped per-decision time distributions. Do not silently substitute one for the other.

### 4.3 Parameter handling

- Retain `BEB beta=1.0` and `BFS3 K=1,C=2,D=15` as pilot anchors only.
- Before confirmatory evaluation, define a small registered candidate grid from the original source/configuration and choose settings using a separate development split or explicit resource-budget calibration—not the final test outcomes.
- Report parameter sensitivity rather than selecting the best parameter after seeing test results.
- Do not describe the current pilot settings as optimal, matched, or paper-reproduction settings.

### 4.4 Outcomes and analysis

Primary outcome should be paired per-MDP discounted return under the fixed test MDP set. Report paired differences with uncertainty intervals and a declared test procedure. Secondary outcomes: offline time, online time per decision (with exact normalization), total wall time, sampled RSS, OS/cgroup high-water RSS if available, and timeout/cap-hit rate. Keep the unresolved S3 statistical-notation ambiguity open until its intended interpretation is independently established; do not retrofit the paper's procedure by guesswork.

## 5. Open blockers carried forward

- S3 paired sampled Z-test notation ambiguity remains unresolved.
- F6 formula generation remains incomplete; do not substitute a different formula set.
- GAP-06 safe-simulations protocol discrepancy remains documented; do not rewrite historical experiment files.
- No 500-MDP full reproduction has been performed.
- No fair BEB-vs-BFS3 head-to-head has been run.
- The v8.96/v8.97 descriptive pilots remain diagnostic only.

## 6. Regression and evidence

This version adds a standalone sampler calibration script and its machine-readable output. No native BBRL source was modified. The native source tree remains byte-preserved. Existing v8.97 focused test result is retained; no new full regression is claimed in v8.98 because the changes are audit documentation plus a standalone calibration script.

Historical P0–P11 and Track A remain preserved. `current/v6.2` remains the active development line.
