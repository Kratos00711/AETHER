# P8 — Confirmatory protocol freeze

## Purpose

P8 freezes the P9 experiment code, environment lock, configs, primary estimands,
statistical procedures, policy/session splits, and confirmatory seed streams.
The authoritative master plan remains `source/TRIAGE_Master_Plan_v1.md` and is
not edited. `prereg/prereg_v1.md` is the versioned operational supplement for
E1–E7; `prereg/seed_manifest_test.json` is the exact seed registry; and
`prereg/freeze_integrity.json` binds both documents to the config/source hashes.

## Seed hygiene

The first candidate seed family (entropy `2026112901`) was used in reduced
smoke tests before a freeze. Those candidate roots were permanently retired.
The final confirmatory family uses entropy `2026112917`; it was not used in any
smoke test. The retired roots are enumerated in the frozen seed manifest.
Development-only smoke tests used separate roots and reduced configurations.

## Freeze procedure

1. Run the complete development test suite and phase/runtime-lock checks.
2. Run `python scripts/create_phase8_freeze.py` exactly once. It writes the
   pre-registration, seed manifest, and freeze-integrity record; it refuses to
   overwrite an existing manifest or run after P9 result files exist.
3. Regenerate the repository checksum manifests.
4. Commit the complete frozen source and create the Git tag `prereg-freeze`.
5. Confirm the work tree is clean and the tag points to `HEAD`.
6. Run `python scripts/run_phase9_all.py` once. It verifies the tag, source and
   config hashes, then records every E1–E7 start/completion in a one-shot usage
   ledger. A started or failed experiment is never replayed with the same seed
   stream in that checkout.

## Guardrails

- No changes to the frozen master plan.
- No tuning against P9 test results.
- No replacement seeds or outcome-based exclusions.
- Any code/protocol defect found after the freeze requires a documented
  amendment and a newly generated, disjoint seed family; do not patch and
  silently continue the original confirmatory run.
- P10 analysis may add analysis scripts and reports, but must not modify P9
  raw results or the frozen experimental code.
