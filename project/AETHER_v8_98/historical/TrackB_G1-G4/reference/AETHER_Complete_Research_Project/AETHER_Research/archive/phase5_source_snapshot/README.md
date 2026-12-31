# Historical P5 fixed-budget source snapshot

This directory preserves the exact four source files and configuration whose SHA-256 values are recorded in every immutable fixed-budget P5 chunk under `results/phase5/dev_chunks_final/`. Verify them with `python scripts/verify_phase5_source_snapshot.py`.

The snapshot is historical and intentionally separate from the current source tree, which now includes approved shared-CRR and optional exact-KG API changes. Do not replace these snapshot files with current files.

The equal-wall-clock chunk set records a different source hash for `run_phase5_equal_wallclock.py` (`5595cb6845d62e3e8507e37b1aced23dd7b2eb506edba9c8e805c28acf0c92a4`). The exact matching runner source was not retained in the original artifacts. The current runner is not represented as that historical source. The wall-clock chunks and aggregate remain available for analysis/re-aggregation, but exact execution-source reconstruction is incomplete for that sub-study.
