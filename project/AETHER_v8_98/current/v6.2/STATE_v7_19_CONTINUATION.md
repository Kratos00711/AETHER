# AETHER v7.19 — Continuation State

Active branch: `current/v6.2`  
Latest checkpoint: v7.19  
Base checkpoint: v7.17

## Immediate next work
1. Extend DQN CPU repeatability to spawned-worker execution if the environment can support a stable, bounded test; keep CUDA/GPU explicitly out of scope until a device-specific protocol exists.
2. Run controlled complete-suite partitions and record every partition outcome; do not infer full-suite status from targeted tests.
3. Integrate the draft evaluation contract into experiment preflight without allowing it to generate or consume confirmatory seeds.
4. Add explicit cost-model review workflow: evidence artifact, reviewer identity/approval record, assumptions, units, sensitivity and applicability. A matching ID/digest alone is not scientific validation.
5. Add end-to-end lifecycle tests that prove each declared phase is actually recorded for each family, not just registry-schema validation.
6. Reassess G0–G6 only when their registered evidence requirements are met. Do not promote a gate based on infrastructure tests.

## New modules and tests
- `src/aether_v6/evaluation_contract_v719.py`
- `tests/test_evaluation_contract_v719.py`
- `tests/test_lifecycle_registry_validation_v718.py`
- `tests/test_repeatability_all_families_v718.py`

## Worker envelope
`aether.spawn-result.v1` remains the schema. Output blobs are limited to 256 MiB and record payloads to 4 MiB. Limits are transport safeguards, not research compute caps.

## Validation boundary
Targeted tests passed as recorded in `CURRENT_STATUS_v7_19.md`. Full integrated suite remains NOT VERIFIED. No new confirmatory experiments or seeds were run.
