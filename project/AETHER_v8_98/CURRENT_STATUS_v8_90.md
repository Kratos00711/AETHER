# AETHER current status — v8.90

- Active branch: `current/v6.2`
- Parent checkpoint: v8.89
- Date: 2026-12-05
- Batch: BBRL FDM prior/sampler invariant audit.
- Added local invariant audit for accurate and inaccurate priors and sampled transition models across GC, GDL and Grid.
- Accurate prior/test distribution identity: true for all three benchmarks.
- Inaccurate prior: unit concentration over every successor state; structured task/test distribution and reward tensor preserved for all three benchmarks.
- Sampled transition rows: 133 total; all normalized within 2.23e-16 maximum absolute row-sum error; zero zero-concentration support violations.
- Focused validation: 3 new tests passed; all BBRL/FDM-focused regression tests including v8.90: 334 passed in 8.97 seconds.
- This is a local implementation invariant audit only. It does not establish upstream RNG/parser/C++/algorithm parity or empirical BBRL results.
- Native BBRL source admission remains BLOCKED. Official publisher S1/S2/S3 bytes remain unavailable. No confirmatory experiments, tuning, paper results, or gate promotions.
- Broader full repository suite remains NOT VERIFIED; v8.89's attempt timed out at the 120-second cap.

See `AETHER_v8_90_FDM_Prior_and_Sampler_Invariant_Audit.md` and `STATE_v8_90_CONTINUATION.md`.
