# P9 E3 runtime amendment 2 — 29 November 2026

## Why amendment 2 replaces amendment 1

A review of the historical P5 precision record found that amendment 1 had
unnecessarily increased the N=4 and N=16 seed counts from 30 to 117. The
approved absolute 95% paired-CI half-width target (0.01 normalized regret)
was already met at 30 seeds for both N=4 and N=16. N=64 required 117 seeds;
N=256 used 40. This is documented in
`results/phase5/P5_PRECISION_REANALYSIS.md`.

Amendment 1 was stopped before producing an output. Its seed streams are
permanently retired and will not be replayed. The usage ledger records the
attempt as `abandoned_no_retry`.

## Frozen E3 design for amendment 2

| N | Paired seeds | Historical precision rationale |
|---:|---:|---|
| 4 | 30 | Absolute CI half-width target met at 30; interval includes zero |
| 16 | 30 | Absolute CI half-width target met at 30 |
| 64 | 117 | Historical precision reanalysis used 117 |
| 256 | 40 | Historical precision reanalysis used 40 |

The design remains 30 ticks, five allocation methods, equal total simulation
budget, the same batch/budget settings, and the separate 0.5-second
allocator-call equal-wall-clock comparison with 30 seeds per N. The primary
contrast, normalized regret, bootstrap slope, and Holm-adjusted comparisons
are unchanged.

## Seed handling

The P8 original E3 roots and amendment 1 roots are both retired. Amendment 2
uses fresh seed-family entropy `2026112931`; exact scenario seed lists and
config/source hashes are in `prereg/amendment_E3_v2.json`. E1/E2 results remain
unchanged. E4–E7 retain their original P8-frozen, untouched seed streams.

## Execution

Run `scripts/run_phase9_e3_amendment_2.py` and then
`scripts/run_phase9_remaining_v2.py`. The latter completes E4–E7 once, without
replaying E1/E2 or any retired E3 seed family. The final P9 run index must cite
E1/E2 original results, E3 amendment 2, and E4–E7 original results.
