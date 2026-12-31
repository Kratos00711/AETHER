# AETHER v8.97 — BFS3 Native Paired-Prior Pilot with Resource Sampling

**Date:** 2026-12-05  
**Parent:** v8.96  
**Active development line:** `current/v6.2`

## Executive result

Executed a low-parameter native BBRL BFS3 pilot on GC, GDL, and Grid, with accurate and inaccurate offline priors for each benchmark. All six conditions completed and passed serialized-result integrity checks. The same v8.95 30-MDP test experiment file was reused byte-for-byte within each benchmark's accurate/inaccurate pair.

BFS3 parameters were `K=1`, `C=2`, `D=15`. These are valid low-end settings drawn from the BBRL checked-in low BFS3 parameter grid; they are pilot settings, not a tuned or paper-reproduction configuration.

## Execution gates

All 24 subprocesses (offline learning, agent decompression, experiment run, result decompression for six conditions) exited successfully. Every result contained 30 MDPs, 30 reward vectors, 250 rewards per vector, gamma 0.95, horizon 250, safeSim true, and zero trailing bytes. Accurate/inaccurate pairs reused the same test experiment bytes per benchmark.

Focused regression: `349 passed, 910 deselected`.

## Resource instrumentation

The runner sampled process-tree RSS and cumulative CPU using the existing `ProcessTreeSampler` (`psutil`) at approximately 25 ms polling intervals. This is a sampled process-tree sum/peak, not an OS-exact high-water mark; very short subprocesses may have only two samples. GPU memory was not requested. Resource fields remain explicitly method-labelled.

| Benchmark | Accurate run peak RSS | Inaccurate run peak RSS | Accurate wall | Inaccurate wall |
|---|---:|---:|---:|---:|
| GC | 3,239,936 B | 3,338,240 B | 0.435 s | 0.537 s |
| GDL | 3,518,464 B | 3,440,640 B | 0.231 s | 0.281 s |
| Grid | 5,918,720 B | 6,094,848 B | 0.920 s | 1.203 s |

These are pilot process measurements on this execution environment and must not be treated as portable resource guarantees. Offline-learning and decompression subprocesses were also sampled and their individual records are retained in the JSON summary.

## Interpretation and limitations

This establishes that the native BFS3 pipeline can construct agents from both prior distributions, run the three common 30-MDP test sets, serialize and parse results, and capture sampled process-tree resource metrics. It does not establish statistical significance, optimal BFS3 parameters, paper-level means, or full 500-MDP reproduction. The small `K=1` setting is intentionally a low-cost smoke/pilot configuration. No performance superiority claim is made.

The S3 paired sampled Z-test notation ambiguity remains open and must not be silently resolved. F6 formula generation remains incomplete. Historical P0–P11 and Track A remain preserved; `current/v6.2` remains the active line.

## Evidence

- Runner: `external_evidence/BBRL/native_pilot_v897/run_v897_bfs3_rss_pilot.py`
- Machine-readable summary: `external_evidence/BBRL/native_pilot_v897/V8_97_BFS3_RSS_PILOT_SUMMARY.json`
- Per-condition parsed summaries: `external_evidence/BBRL/native_pilot_v897/parsed/`
- Raw stdout/stderr/commands: `external_evidence/BBRL/native_pilot_v897/logs/`
- Native binaries and copied input distributions/experiments: `external_evidence/BBRL/native_pilot_v897/bin/`, `data/`
- Focused tests: `AETHER_v8_97_FOCUSED_TEST_RESULT.txt`

## Next gate — v8.98

1. Compare BFS3 and BEB only under a deliberately specified, common parameter/protocol design; do not compare the current pilot means as if parameters or compute budgets were matched.
2. Add a longer-duration sampling check to characterize RSS sampling sensitivity and retain sampled-vs-high-water distinctions.
3. Consider a second low-end BFS3 setting (e.g. registered K/C/D combination) before increasing MDP count.
4. Audit native counters and exact resource accounting before staging any 500-MDP conditions.
