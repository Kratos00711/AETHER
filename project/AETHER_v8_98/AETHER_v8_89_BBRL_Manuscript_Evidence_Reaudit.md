# AETHER v8.89 — BBRL institutional-manuscript evidence re-audit

**Active branch:** `current/v6.2`  
**Parent checkpoint:** v8.88  
**Date:** 5 December 2026  
**Scope:** second-source audit of BBRL Appendix B/C, independent fixture checks, and a source-aware historical paired comparison routine.

## 1. New source route and boundary

The University of Liège ORBI repository exposes an institutional-hosted full manuscript, *Benchmarking for Bayesian Reinforcement Learning*. Its printed pages 32–34 contain Appendix B's formal GC, GDL and Grid FDM definitions; printed pages 34–35 contain Appendix C's paired sampled Z-test. The inspected PDF is a distinct access route from the publisher's individual S2/S3 supporting-information PDFs.

**Important boundary:** the ORBI-hosted PDF was inspected through browser-extracted text and page images, but its raw PDF bytes were not downloaded into this workspace and therefore have no local SHA-256. This does not mean the official PLOS S2 or S3 files were retrieved. Both official supplement byte states remain `false`; the native BBRL source archive also remains unavailable.

## 2. Appendix B — independent equation-to-fixture audit

A new independent transcription reconstructs the equations directly rather than calling the existing fixture builders. It then compares all values against both the Appendix B fixture in v8.21 and the development benchmark definitions in v7.79.

| Benchmark | State/action/successor tensor | Appendix fixture mismatches | Development tensor mismatches | Reward mismatches |
|---|---:|---:|---:|---:|
| GC | 5 × 3 × 5 | 0 | 0 | 0 |
| GDL | 9 × 2 × 9 | 0 | 0 | 0 |
| Grid | 25 × 4 × 25 | 0 | 0 | 0 |

The arrays encode FDM/Dirichlet concentration weights, not normalized transition probabilities. The Grid uses `n(i,j)=5(i-1)+j` and action order `up, down, left, right`. The two goal-adjacent actions, `(4,5), down` and `(5,4), right`, reset to `(1,1)` and yield reward 10; state 25 remains unreachable. The expected reward tensors also match all three existing development fixtures exactly.

The older Generalised Chain FAQ transcription and Appendix B are intentionally kept as distinct source-specific variants: FAQ fixture state-5 row `[1,0,0,0,1]`; Appendix B state-5 row `[1,1,0,0,1]`. No source has been overwritten to force agreement.

## 3. Appendix C — historical paired sampled Z-test

The accessible manuscript specifies comparisons on the **same N sampled MDPs**, defines paired differences `d_i = R_A(M_i) - R_B(M_i)`, and states `N >= 30` for its normal-approximation claim. Its hypotheses are directional (`H0: μ_d = 0`, `Hα: μ_d > 0`), and its 95% one-sided cutoff is 1.645.

The dispersion equation is internally ambiguous: it labels `s̄_d` a standard deviation but prints `(1/N) Σ (x̄_d - d_i)^2`, which is a mean squared deviation without a square root. Appendix C then uses `σ_d / sqrt(N)` in the Z statistic. The v8.89 routine therefore reports three separate branches: (1) the printed quantity used literally as `σ_d`; (2) its square root, the population SD; and (3) the conventional sample SD. It does not silently declare one branch to be the unique source interpretation.

Two more textual limitations are recorded: Step 3 states `Z > Zα`, while the Step 4 decision bullet says `Z >= Zα`; and the manuscript calls a non-rejection result “not significantly different.” That is not a formal equivalence test. The implementation follows the Step 4 `>=` decision bullet while preserving the boundary inconsistency in the result.

The implementation aligns agent results by explicit MDP identifier, rejects any mismatch in sampled MDP sets, and withholds significance decisions below `N=30`. A deterministic 30-pair fixture is stored only as a software test fixture; it is not empirical evidence and is not represented as a reproduced BBRL result.

## 4. v8.88 release-linked commit evidence retained

The preceding v8.88 checkpoint records the full commit permalink reached by following the official 2.0 release page's abbreviated `5bc9913` link:

`5bc9913f022973dee8b5890fbae15edb900fdb0f`

This remains a **release-linked commit identity**, not independently verified Git tag-object/API mapping. Fresh retrieval attempts for the codeload archive, tag-ref API endpoint, and commit API endpoint failed again (see `diagnostics/BBRL_NATIVE_SOURCE_ACQUISITION_ATTEMPT_v889.json`). No source archive bytes, exact license bytes, parser source, CMake graph, or native build are admitted.

## 5. Validation

- New Appendix B independent-reconstruction and provenance tests: 6 passed.
- New source-aware historical paired-Z tests: 6 passed.
- v8.88 release-pin, v8.87 release-evidence and v8.21–v8.23 Appendix B/C regression tests were run with the new tests: **36 passed**.
- The generated synthetic 30-pair fixture meets the manuscript's sample-size condition but is explicitly non-empirical.
- All 49 BBRL/FDM test modules: **331 passed in 4.65 seconds**.
- A broader 196-module / 1,242-test full-suite attempt reached approximately 69% before the 120-second execution cap; this is recorded as timed out, not passed or failed.
- The complete repository test suite therefore remains unverified in this checkpoint.

## 6. Gate and protocol decision

**Native BBRL source admission remains BLOCKED.** The ORBI manuscript supports Appendix B/C research and fixture validation, but it does not supply the official S2/S3 PDF bytes or the BBRL 2.0 source archive. No parser verification, native C++ build, algorithm parity claim, confirmatory experiment, tuning campaign, paper result, or research-gate promotion is made.

Historical BBRL's sampled-MDP comparison remains separate from AETHER's prospective matched-budget information/computation/wall-clock evaluation.

## 7. Artifacts

- `src/aether_v6/bayes_rl_bbrl_manuscript_reaudit_v889.py`
- `src/aether_v6/bayes_rl_bbrl_historical_z_v889.py`
- `tests/test_bayes_rl_bbrl_manuscript_reaudit_v889.py`
- `tests/test_bayes_rl_bbrl_historical_z_v889.py`
- `tools/audit_bbrl_manuscript_reaudit_v889.py`
- `diagnostics/BBRL_ORBI_MANUSCRIPT_REAUDIT_v889.json`
- `diagnostics/BBRL_ORBI_MANUSCRIPT_REAUDIT_VALIDATION_v889.json`
- `diagnostics/BBRL_HISTORICAL_PAIRED_Z_TEST_FIXTURE_v889.json`
- `diagnostics/BBRL_NATIVE_SOURCE_ACQUISITION_ATTEMPT_v889.json`

## Sources

- University of Liège ORBI institutional manuscript: https://orbi.uliege.be/bitstream/2268/185881/1/BBRL.pdf
- Published article: https://doi.org/10.1371/journal.pone.0157088
- BBRL 2.0 release: https://github.com/mcastron/BBRL/releases/tag/2.0
- Release-linked commit permalink: https://github.com/mcastron/BBRL/commit/5bc9913f022973dee8b5890fbae15edb900fdb0f
