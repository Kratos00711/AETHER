# AETHER v7.28 Change Log

## Execution contracts
- Added wall-clock measurement method to `ExecutionContext` and `ResourceRecord`.
- Propagated wall-clock provenance through instrumentation, pipelines, isolated phases, and phase aggregation.
- Added completed-record contract validation to direct family pipelines and isolated lifecycle boundaries.
- Added one shared complete execution-context identity validator and applied it at direct, fork, and spawn boundaries.

## Launcher / seed inventory
- Added static AST audit for experiment RNG use and registered pipeline launch calls.
- Added JSON diagnostic inventory for 108 Python files and 33 experiment scripts.

## Runtime memory
- Reworked nested Dynamic VOC inner Monte Carlo to process outer samples in bounded batches of 256.
- Added a seeded numerical equivalence test against the single-batch reference formula.

## Integrated test operations
- Added resumable pytest progress journal and suite runner.
- Completed the full suite: 672 passed, 0 failed, 0 skipped, 13 warnings.

No confirmatory seeds, scientific experiment outputs, historical evidence, or gate decisions were changed.
