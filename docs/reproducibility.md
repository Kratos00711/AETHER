# Reproducibility guide

## Verify the published snapshot first

```bash
python tools/verify_snapshot.py
```

This standard-library-only helper checks every original member against `archive/FILE_MAP.json`, including chunked objects. It does not import research code, allocate experiment seeds, run training or alter the preserved snapshot.

## Choose the exact research environment

The repository is an archive of multiple Python research snapshots plus native C++ evidence. It is not a single newly packaged application with one universal entrypoint.

- Active Python source: `project/AETHER_v8_98/current/v6.2/src`.
- Original programme and dependencies: `project/AETHER_v8_98/historical/main_P0-P11_TrackA`.
- Frozen Track B v4 source/protocol/execution: `project/AETHER_v8_98/historical/TrackB_release_v4`.
- Native BBRL source/build evidence: `project/AETHER_v8_98/external_evidence/BBRL`.

Use a new virtual environment and the requirements/configuration belonging to the chosen snapshot. Preserve its source hashes, inputs, protocol, worlds and seed dispositions. Some native records are Linux-specific; CPU/GPU and Windows/POSIX behavior must not be assumed equivalent.

## Tests and historical receipts

Preserved broad Windows runs report 1,533 passed / 15 skipped / 23 failed and a separate coverage invocation 1,535 passed / 15 skipped / 23 failed. These are historical invocations, not tests rerun for this public repository. Other checkpoints have their own focused/full receipts.

The repository's publication checks validate data preservation and restoration tools. They do not certify scientific gates or reproduce the research experiments.

## Do not replay historical confirmatory seeds

Read the owning protocol, consumed/retired root ledgers and latest prerequisite dossier before running archived experiment entrypoints. Preserved one-shot outputs, smoke roots and quarantined F914 material must not be silently reused as fresh evaluation data. The stored prospective comparator gate remains open.

## Interpretation rules

1. Keep training, selection, validation and held-out evaluation separate.
2. Keep planner posterior randomness separate from the true evaluation world.
3. Compare methods on a common objective, information set and declared resource boundary.
4. Retain failures, timeouts and incomplete jobs.
5. Distinguish mathematical reference checks, development pilots, confirmatory outcomes, internal recomputation and external review.
6. Do not add overlapping test counts or pool unrelated study effect estimates.
