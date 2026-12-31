# P5 precision reanalysis

**Evidence:** existing immutable sustained development chunks and aggregate.
**No new seeds were generated; frozen test seeds were not used.**

The approved secondary precision scale divides raw regret differences and confidence limits by the Arena-N payoff range, 7. The absolute target is a 95% paired-bootstrap CI half-width no larger than 0.01 normalized regret units (0.07 raw payoff units). The original relative 10%-of-effect target remains visible and is not retroactively marked as passed.

| N | Paired seeds | Raw mean difference | Normalized mean difference | Normalized CI | Conservative half-width | Absolute target | Original relative target |
|---:|---:|---:|---:|---:|---:|---|---|
| 4 | 30 | -0.02932 | -0.00419 | [-0.01377, 0.00496] | 0.00958 | met | not met |
| 16 | 30 | -0.04757 | -0.00680 | [-0.01092, -0.00269] | 0.00412 | met | not met |
| 64 | 117 | -0.07020 | -0.01003 | [-0.01098, -0.00907] | 0.00096 | met | met |
| 256 | 40 | -0.07361 | -0.01052 | [-0.01151, -0.00957] | 0.00099 | met | met |

## Interpretation

- The absolute precision target is met at all four N values on the existing paired bootstrap intervals.
- N=4 remains statistically inconclusive for global versus equal split because its interval includes zero. Precision does not imply a nonzero effect.
- N=16's interval is below zero and favours global versus equal split in this development sample; this is not evidence of superiority over per-agent adaptive allocation.
- The original relative precision criterion remains unmet at N=4 and N=16. The new absolute criterion is a separately approved practical precision rule, not a retroactive change to the historical result.
- No P5 non-inferiority or superiority conclusion is inferred from this precision re-expression.
