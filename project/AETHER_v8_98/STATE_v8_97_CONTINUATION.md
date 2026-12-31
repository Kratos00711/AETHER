# AETHER v8.97 Continuation

Continue from this full workspace. Active development line `current/v6.2`; preserve historical/frozen P0–P11 and Track A.

Read first:
- `AETHER_v8_97_BFS3_RSS_Paired_Prior_Pilot.md`
- `CURRENT_STATUS_v8_97.md`
- `external_evidence/BBRL/native_pilot_v897/V8_97_BFS3_RSS_PILOT_SUMMARY.json`
- `external_evidence/BBRL/native_pilot_v897/run_v897_bfs3_rss_pilot.py`

v8.97 ran native BFS3 (`K=1,C=2,D=15`) for GC/GDL/Grid × accurate/inaccurate prior on byte-identical common v8.95 test experiments (30 MDPs each). All six conditions passed parsing and serialization gates. 24 subprocesses exited 0. Focused tests: 349 passed, 910 deselected.

Resource accounting now samples process-tree RSS and CPU using the existing `ProcessTreeSampler` at ~25 ms. It is a sampled peak, not OS-exact high-water mark. Peak RSS and CPU, sample counts, commands, stdout/stderr hashes, and logs are in the summary. No GPU memory was requested.

Next v8.98: design a fair protocol-matched BEB/BFS3 comparison; validate sampling sensitivity; add another low-end BFS3 setting if useful; only then assess scaling toward 500 MDPs. Do not compare current pilot means as if compute budgets/parameters were matched. S3 ambiguity and F6 timeout remain open. Full paper reproduction remains incomplete.
