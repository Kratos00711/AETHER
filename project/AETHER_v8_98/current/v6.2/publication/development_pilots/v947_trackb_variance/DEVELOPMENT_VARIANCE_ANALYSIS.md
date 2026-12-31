# Track B corrected-G4 development variance pilot

**Classification:** development-only, for variance planning; not confirmatory.

Source `publication/v9_13_independent_scientific_audit/run_corrected_g4.py` SHA-256 `d7fb0cff1cf9f6e7e9ec0e6cfa2789495aba80cb0fed5415ae526fa9a58319eb`. The runner imports only source definitions and does not call its `main()` or entropy seed allocator. The prior development-selected signal weight 0.5 was held fixed. 64 fixed synthetic task roots were used; exact literal overlap with the archive inventory: 0. The manifest is `ab140c5e9ad135bc780cdd6614df5b14be2a67ed8503371c1ff89389e4b9e709` and the registry logged 64 handoffs.

Paired SD (dynamic minus pair-aware fixed prior) = 0.05108; one-sided 95% upper SD bound = 0.05995.

| Per-contrast alpha | Hypothetical delta | N at 80% power | N at 90% power |
|---:|---:|---:|---:|
| 0.05 | 0.01 | 284 | 380 |
| 0.05 | 0.02 | 73 | 97 |
| 0.05 | 0.03 | 34 | 44 |
| 0.05 | 0.05 | 14 | 18 |
| 0.0125 | 0.01 | 404 | 517 |
| 0.0125 | 0.02 | 104 | 132 |
| 0.0125 | 0.03 | 48 | 61 |
| 0.0125 | 0.05 | 20 | 24 |

These calculations use a paired-t noncentrality model and conservative SD bound. Delta values are scenarios, not a selected MDE; alpha=.0125 is only a four-stratum Bonferroni sensitivity. This pilot is one corrected-G4 configuration and does **not** estimate the frozen H2 fixed-three-query contrast. Do not use it as final N. Need a variance pilot for the exact registered estimand, full-condition stability, selected practical effect and multiplicity; transformed historical disjointness is still unproven. No confirmatory seeds or runs.
