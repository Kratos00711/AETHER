# AETHER v6.75 — Continuation State

Active branch: `current/v6.2`. Base: complete v6.74 workspace. v6.75 is an audit-only increment.

## Findings to implement in v6.76
- Isolated command wall time is always mislabeled as `inference_seconds` regardless of command phase.
- BMPS protocol merges shortlist-validation and held-out-test time into `scoring_seconds` despite timing the phases separately.
- Timeout handling does not explicitly terminate spawned descendants/process groups.
- CPU `RUSAGE_CHILDREN` scope and actual RSS fallback provenance are not explicit in output metadata.
- No safe phase-record aggregation helper exists; full pipeline wall time must be measured independently rather than inferred by summing isolated command durations.
- ResourceRecord lacks distinct `validation_seconds` and `test_seconds` fields.

## Restrictions
No benchmark-scale runs, new seeds, confirmatory runs, DQN 5M-step training, or h=25 DP sweep. Do not change research gate state. Preserve historical evidence and native-work-unit distinctions.

## Next
Implement the above in v6.76, add adversarial tests, run focused resource/BMPS suites, update master plan/status/continuation and create a complete workspace checkpoint.
