# AETHER P0–P11 integrated research release

**Release date:** 29 November 2026  
**Repository/package code version:** `aether-research` 1.8.0 (the frozen P8 software version; post-freeze research outputs are added without mutating the frozen source/runtime snapshot)  
**Final release tag:** `p0-p11-integrated-2026-11-29`  
**P8 freeze tag:** `prereg-freeze`  
**P9 amendment tag:** `p9-amendment-e3-v2`

## Included

- Complete P0–P7 implementation, development evidence, reports, and archived source snapshots.
- P8 frozen operational preregistration, exact confirmatory seed manifest, source/config/runtime integrity record, and freeze report.
- P9 E1–E7 confirmatory outputs, result index, seed-use ledger, E3 amendment history, and final execution report.
- P10 cross-phase analysis, machine-readable hypothesis/claim ledger, Pareto and phase-diagram CSVs, recovery confidence intervals, and figures.
- P11 related-work/novelty/name audit, search log, and BibTeX references.
- Frozen master plan, byte-identical to the approved SHA-256 recorded in the project status and P8/P9 manifests.
- Git metadata and tags are included in the archive so `prereg-freeze` and P9 amendment provenance remain inspectable.

## Scientific status

P9 is complete as an execution phase. H1–H5 do not pass their registered primary gates. E6 shows a bounded forgetting benefit on four synthetic shift regimes; BOCPD alarm detection fails at the registered threshold. P10 records these outcomes without post-hoc tuning. P11 finds substantial prior art and a direct TRIAGE name collision. The current work is not ready for a full algorithmic superiority paper; a narrower empirical/negative-results framing requires independent expert review and external benchmark validation.

## Verification

The release test suite, phase-0 integrity checks, runtime lock checks, byte-identical master-plan check, P8 freeze hashes, P9 result hashes, and P10-to-P9 provenance binding are required to pass before distribution. See `TEST_RESULTS.txt`, `SHA256SUMS.txt`, and the phase-specific reports.
