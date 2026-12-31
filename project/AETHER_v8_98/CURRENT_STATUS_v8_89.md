# AETHER current status — v8.89

- Active branch: `current/v6.2`
- Parent checkpoint: v8.88
- Date: 2026-12-05
- Batch: BBRL ORBI manuscript Appendix B/C re-audit and source-aware paired Z implementation.
- Second access route: University of Liège ORBI full manuscript; browser text and page images inspected for printed pp. 32–35.
- Appendix B: independently reconstructed GC/GDL/Grid transition concentration tensors and rewards; full mismatch count is 0 against both v8.21 Appendix B fixtures and v7.79 development fixtures.
- The FAQ-vs-Appendix-B GC state-5 row discrepancy is preserved as two source-specific variants.
- Appendix C: paired same-MDP directional one-sided test, N>=30 source condition, 1.645 cutoff, variance/SD formula ambiguity and `>`/`>=` boundary wording all explicitly recorded.
- New paired routine enforces equal MDP identity sets, reports three dispersion interpretations, and withholds inferential decisions below N=30.
- Focused validation: 36 tests passed across v8.89 + v8.88 + v8.87 + v8.21–v8.23 regression modules.
- ORBI raw PDF bytes are not saved locally; no PDF SHA-256 is claimed. Official PLOS S2/S3 bytes remain unretrieved.
- Release-linked commit identity from v8.88 remains `5bc9913f022973dee8b5890fbae15edb900fdb0f`; Git tag object/API mapping and archive bytes remain unverified.
- Native source admission remains BLOCKED. No C++ build, parser parity, confirmatory experiment, tuning campaign, paper results, or gate promotion.
- All 49 BBRL/FDM test modules: 331 passed in 4.65 seconds.
- Broader 1,242-test repository suite reached approximately 69% before the 120-second execution cap; timed out, not classified as pass/fail.

See `AETHER_v8_89_BBRL_Manuscript_Evidence_Reaudit.md` and `STATE_v8_89_CONTINUATION.md`.
