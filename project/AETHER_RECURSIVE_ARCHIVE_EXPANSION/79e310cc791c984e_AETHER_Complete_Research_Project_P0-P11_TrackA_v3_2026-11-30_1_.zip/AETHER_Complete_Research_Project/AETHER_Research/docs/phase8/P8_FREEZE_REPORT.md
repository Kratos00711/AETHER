# P8 freeze report

**Freeze tag:** `prereg-freeze`  
**Freeze commit:** `e91c005f45640c2be91329a0c28a463a98d2396f`  
**Freeze date:** 29 November 2026  
**Master plan SHA-256:** `c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6`

## Frozen artifacts

- `prereg/prereg_v1.md`: operational E1–E7 pre-registration supplement.
- `prereg/seed_manifest_test.json`: exact confirmatory seed registry.
- `prereg/freeze_integrity.json`: binds the pre-registration, seed manifest, 11 configuration files and 36 source/runtime files.
- `configs/phase9/`: frozen E1–E7 experiment configurations.
- `scripts/run_phase9_all.py`: original one-shot orchestrator; verifies the freeze tag and hashes, and refuses replay.

## Seed hygiene

The first candidate family (entropy `2026112901`) was exposed in reduced
dry-run smoke tests and was permanently retired. The confirmatory family
(entropy `2026112917`) was fresh at freeze time and was not used in smoke tests.
The exact derived roots are listed in `prereg/seed_manifest_test.json`.

The master plan was not edited. P8 does not imply any P9 result or hypothesis
pass; it freezes the protocol before confirmatory execution.

## Subsequent execution amendments

P9 E1/E2 were run from the P8 freeze commit. The original E3 run exceeded the
execution limit and its seed family was retired. E3 amendment 1 was stopped
before output because it unnecessarily inflated N=4/N=16 sample counts; those
roots were also retired. E3 amendment 2 uses a third fresh family and the
historical P5 precision-qualified counts (30,30,117,40). These amendments are
recorded separately and do not change the P8 tag or its frozen artifacts.
