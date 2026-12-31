# v9.14 files.zip reconciliation against current/v6.2

**Source:** `D:\Research Paper\AETHER\Versions\files.zip` (3,412,696 bytes), preserved byte-for-byte at `AETHER_v8_98/current/v6.2/publication/supplemental_v914_candidate_evidence/supplied_files.zip` with SHA-256 sidecar. Inspected as data; no bundled scripts were executed and no reproduction or comparison was run.

## Integrity and contents

- Outer ZIP: CRC check passed; four entries: implementation report, slim reviewer ZIP, workspace patch ZIP, and `Archives changed.txt` warning.
- Both nested ZIPs: CRC checks passed. The report's SHA-256 prefixes match the actual nested ZIPs. The slim package's 200 listed file hashes and patch's 23 listed file hashes were verified with zero mismatches. No unsafe ZIP member paths were found.
- Slim package: 236 entries (19,347,033 uncompressed bytes), containing Track A evidence, corrected Track B v4 replication, frozen Track B source, v9.14 exact-analysis outputs, tests, and a reproduction script.
- Workspace patch: 30 entries (263,889 uncompressed bytes), chiefly additive v9.14 files plus `PATCH_test_rng_source_review_v730.diff`.

## Branch reconciliation

The report identifies its input as v9.11 plus v9.13, not the controlling v9.44 registry checkpoint. Comparing the patch with current `current/v6.2` shows the v9.14 publication files and three tests are absent; `tests/test_rng_source_review_v730.py` exists but differs. This patch must not be blindly overlaid. Its RNG tests and static review can be reconciled as candidate inputs to the current scanner, after checking semantics and source hashes.

## Potentially useful evidence (not adopted as current findings)

- The report describes exact allocation and stopping grids for a Track B parity-chain testbed, with a pair-aware fixed baseline. It reports a default dynamic-minus-pair-aware difference of +0.0401 and explicitly says the protocol was written after prior results were known and is not blind or independent.
- The grid may help specify synthetic benefit, tie, and failure regimes. It does not establish superiority on the planned BMPS / dynamic-VOC comparator panel or general external domains.
- The S4 note explicitly excludes faithful dynamic-VOC and BMPS comparator runs. The S6 table says Track A and Track B use different pipelines and does not validate a shared evaluator.
- The F914 seed-disjointness scan checks only selected text formats and 9–10 digit numbers. It is not a derived-stream or archive-wide disjointness proof. Because the included report says this family was consumed in its cross-check, reconcile its ownership with the current seed inventory before any use; do not rerun the supplied reproduction script under the present authorization.
- Reported 1,457-pass test results are for Linux/Python 3.12.3; 13 torch-dependent tests were skipped, and CPython 3.13.5 was not tested. These are source-reported results, not rerun here.

## Status correction for evidence accounting

The current `current/v6.2` branch is development-only and has no newly authorized confirmatory run. However, preserved historical Track B v4 materials and the v7.15 publication-path memo describe a prior frozen/preregistered Track B v4 confirmatory run. Therefore broad statements such as “no confirmatory outcomes exist anywhere in the project history” are inaccurate. Future reports must say specifically that no new confirmatory seeds or experiments were generated in this continuation and distinguish prior Track B v4 frozen evidence from the still-open v9.44 Stage 2 protocol/gate.

## Decision

Keep v9.14 content in a separate candidate-evidence lane. Reconcile its exact formulas, grid definitions, source lineage, F914 ownership, and any differences against the present Track B v4 preregistration/results before citing it or updating P4–P7. No Stage 2 gate is promoted by this inspection. Stage 2 remains OPEN/NOT FROZEN; Stage 3 and new confirmatory seed generation remain unauthorized.

## Current gate mapping

- **P3/P4 (comparator and Track B semantics):** the v9.14 exact parity-chain implementation is a useful internal mathematical cross-check for corrected Track B, with an explicit pair-aware fixed baseline. Its `test_analytic_trackb_v914.py` compares closed forms with the v9.13 Bellman/simulation code, but this is same-project testing—not an independent reviewer. Preserve corrected-vs-original information-boundary findings; the v9.14 audit says original G1/H2/G4 evaluators had latent-information leakage, and its mutation test explicitly does not cover every G4 path. This must remain visible in claim scope.
- **P5/P6 (power):** exact 378-point grids and 4,096-root simulation cross-checks are not a final power/MDE analysis for the current BMPS-vs-comparator estimands. Do not substitute them for an independent variance-only power design.
- **P7 (seeds):** F914 was reportedly consumed by the v9.14 cross-check. Reconcile its exact manifest/lineage and membership against all current historical and prospective namespaces; the literal scan alone is insufficient.
- **P8/P9 (resources/reproducibility):** one-machine timing and a slim reproduction script do not establish matched per-method resources or a locked cross-platform analysis/environment bundle.
- **Framework claims:** the S1/S2 parity-chain regime map can inform synthetic benefit/no-benefit/failure hypotheses. It does not implement the end-to-end AETHER THINK–PROBE–ACT candidate, CRR, or a faithful BMPS/dynamic-VOC head-to-head.

The tests inside the ZIP are identified but not executed. In particular, the analytic test calls 20,000-root simulation checks, and the release script reruns Track B outputs from existing seed manifests; these were not rerun because they would consume existing study seeds and do not belong in the current development-only reconciliation.

The shipped S1 result file and pre-run seed-scan report are now reconciled in `publication/AETHER_v9_14_F914_SEED_QUARANTINE.md/.json`. The archive reports 4,096 F914 roots used and a zero-collision search over 45,722 9–10 digit values in an earlier text-only workspace snapshot. Quarantine the interval 914000001–914004096 from reuse; the old scan is not a current or derived-stream disjointness proof and no per-root receipt is included.

## Default Track B formula reconciliation (2026-12-07)

Completed an internal read-only source crosswalk from the v9.14 `analytic_trackb.py` to the current v9.13 corrected replication source and frozen Track B v4 `model.py`/`allocator.py`. Two synthetic formula tests passed: allocation sets and normalized returns match across all 16 screen patterns × 16 latent-quality patterns at default settings (return tolerance 1e-15); adaptive stopping decisions match for both screen outcomes across six costs. The v9.14 generalized grid extends beyond frozen v4's fixed parameters, and its equal-split helper hardcodes projects `(0,1)`, valid only for its default four-project/10-query/three-slot design.

The stopping estimands differ: v9.14 S2 compares against the best fixed budget over 0–3 queries, while frozen v4 H2's primary comparator is fixed three queries. The v9.14 S1 Monte Carlo cross-check used F914 per its report; ownership/disjointness remains unresolved and no F914 seed was generated or rerun. The v9.14 protocol itself says it was post-result and not independent. This internal formula map does not close P4/P7 or establish any superiority claim. See `publication/AETHER_v9_14_TRACKB_FORMULA_RECONCILIATION.md/.json` and source hashes in the Stage 2 evidence index.

## Static F914 literal search (2026-12-06)

Scanned 4,473 text files under the current `current/v6.2` branch (including expanded historical material) and text members of both supplied inner ZIPs for exact whole-number literals in 914000001–914004096. The current branch had no matching F914 literal; the two inner archives exposed only two distinct values in that range (boundary/documentation references), while `run_s1_s2.py` contains a range-based seed construction path. Thus the report's 4,096-value seed family is not represented as a literal manifest in the supplied files.zip. This is only a text-literal result: it neither proves actual runtime consumption in the earlier run nor establishes disjointness against transformed/non-text streams. P7 remains open; a source manifest/lineage receipt and independent reconciliation are required.


## G4 public-information boundary regression test (2026-12-07)

Added `tests/test_v914_corrected_g4_information_boundary.py` in the active development tree. It imports only helper definitions from the existing corrected G4 script (does not invoke `main`, `make_seeds`, or write run results), checks that policy/value signatures use public screen inputs and statically rejects direct latent-quality names in those helpers, and confirms realized reward still depends on the latent environment. Focused validation with the current Track B claim audit: **3 passed**. This addresses the explicit v9.14 test-coverage gap for corrected G4, but it is an internal source regression test, not an independent review or new G4 experiment; no gate status changes.
