# AETHER v8.25–v8.28 — BBRL Statistical Protocol and Source Admission Audit

Date: 2026-12-05. Active development line remains `current/v6.2`.

## v8.25 — Section 3.2 confidence interval: literal source transcription

The author manuscript and PLOS article print the 95% interval as:

`Jbar ± 2 sigma / N`

The same paragraph defines `sigma_pi` as the empirical standard deviation of observed results. Section 3.2's protocol samples `N` MDPs from the test distribution and samples one trajectory on each MDP; the empirical average of those observed returns estimates mean performance over the test distribution.

For independent, identically distributed MDP-level observations with sample standard deviation `s`, the conventional normal-approximation interval for their mean is:

`Jbar ± z_(1-alpha/2) * s / sqrt(N)`

At 95%, `z` is approximately 1.96. Therefore the printed `2*sigma/N` and the conventional `1.96*s/sqrt(N)` are not equivalent. With the same SD estimate, their half-width ratio is approximately `0.98*sqrt(N)`. At N=500 this is approximately 21.9, so the conventional interval is materially wider than the printed expression. This is a mathematical comparison, not a claim that the original C++ exporter implemented either formula in a particular way.

**Interpretation preserved:** the paper may contain a typographical error, may use an undocumented convention, or may be reflected in implementation code. The evidence currently available does not decide among these. We retain the literal formula and expose the conventional alternative. The implementation uses sample SD (ddof=1) and a normal critical value; small-sample or non-normal cases may require a t or distribution-aware interval.

One trajectory per sampled MDP means each observed score includes both variation across MDPs and trajectory randomness. The interval is for the mean performance over the test distribution, not an interval for a single MDP return.

## v8.26 — Native conformance admission checklist

Defined explicit evidence required before native parity: immutable upstream commit SHA, exact source archive and SHA-256, original distribution fixtures, reproducible build environment, native CLI generation, native algorithm execution, native exporter statistics, and resolution of the FAQ/Appendix B GC row discrepancy. Admission remains blocked. Mutable branch snapshots are not accepted as a substitute for an immutable source revision.

## v8.27 — Integrated Section 3.1/3.2 audit

Integrated the Section 3.2 confidence-interval ambiguity with the Appendix C paired one-sided Z-test ambiguity. Both preserve source-literal expressions and separately report conventional statistical interpretations. Neither is asserted to reproduce original BBRL C++ output.

## v8.28 — Source acquisition retry and package

Retried S2, S3 and GitHub immutable-history API retrieval. The PLOS article page independently confirms S2 is titled “MDP distributions in detail” and S3 is titled “Paired sampled Z-test”; direct PDF retrieval through DOI and runtime network retrieval remain blocked in this environment. The article's Section 3.2 and the ORBi author manuscript are accessible and substantiate the displayed confidence interval formula. No supplement PDF bytes are claimed as inspected unless the acquisition diagnostic explicitly records successful retrieval.

The upstream repository is identified by the article as `https://github.com/mcastron/BBRL`, but the exact immutable commit SHA and archive remain unresolved. No C++ build, native execution, or parity test was performed.

## Validation

- Focused v8.25–v8.27 tests plus v8.17–v8.20 and v8.21–v8.23 tests are run and recorded in the build output.
- Python AST parsing and JSON parsing are checked for new artifacts.
- CLI smoke tests cover interval calculation, conformance checklist and integrated audit.
- Full repository suite is not run.

## Unchanged research gates

G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

No confirmatory N=500 experiments, tuning campaigns, gate promotions or paper drafting are performed.
