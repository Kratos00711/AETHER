# AETHER v9.33 — Expanded BMPS Monte Carlo decision-stability sensitivity

## Classification
Development-only numerical sensitivity. No confirmatory seeds, test episodes, or benchmark comparisons were generated.

## Design
- Four fixed posterior states (two-arm symmetric, clear leader, close posterior, three-arm mixed).
- Costs: 0.005, 0.01, 0.02.
- Positive remaining horizons: 2 and 5.
- Monte Carlo samples per EVPI estimate: 128, 512, 2,048, 8,192.
- 48 independent Monte Carlo replicates per cell; 96 state-cost-horizon-sample-size cells.
- Root seed: 93301.
- Runtime: 13.2653 seconds on this local execution; not a cross-machine performance claim.

## Results by Monte Carlo sample count

| Samples | Cells | Mean dominant-action frequency | Minimum dominant-action frequency | Cells below 0.90 | Mixed STOP/COMPUTE cells |
|---:|---:|---:|---:|---:|---:|
| 128 | 24 | 0.650 | 0.417 | 21 | 18 |
| 512 | 24 | 0.767 | 0.500 | 16 | 13 |
| 2,048 | 24 | 0.862 | 0.500 | 10 | 7 |
| 8,192 | 24 | 0.884 | 0.521 | 6 | 0 |

## Interpretation

- More Monte Carlo samples generally improve average dominant-action frequency on this grid, but arm identity remains unstable in symmetric or near-tied states.
- At 8,192 samples, 6/24 cells still have dominant-action frequency below 0.90. This is an important warning against treating a large sample count as a universal stability guarantee.
- No mixed STOP/COMPUTE decisions were observed at 8,192 samples in this finite run. That is grid-specific, not a general guarantee.
- The one-step adapter's positive-horizon action values do not depend on the magnitude of remaining horizon.

## Protocol consequence
Do not choose the final confirmatory Monte Carlo count solely from these results. Before confirmatory execution, specify a decision-stability tolerance, a resource ceiling, and a rule for unresolved near-ties. The same MC count, stream separation, and stopping rule must be used for all compared policies wherever applicable.

## Limitations
This is algorithmic Monte Carlo variability, not evaluation-world uncertainty, expected regret, or policy-value stability. It uses a finite hand-selected posterior grid and one reproducible root seed. It does not establish canonical BMPS fidelity, AETHER superiority, external validity, or general EVPI + Rcomp closure.
