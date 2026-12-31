# P5 KG estimator sensitivity — N=4 development pilot

**Evidence class:** exploratory development-only pilot; 5 paired scenario seeds per policy, 4 policies, 8 decision epochs. Frozen test seeds were not used. This is not a powered comparison.

## Design

Compare the historical P5 Monte-Carlo KG setting (32 MC samples per batch) against exact enumeration of all ordered response sequences for batch size four. The exact enumerator evaluates the same finite-batch posterior-predictive sample-mean expected-improvement estimator; it is not a different Bayesian objective. Both configurations use the same scenario seeds, policy library, N=4, simulation budget, and 8 decision epochs.

## Paired results

Positive regret difference means exact KG has higher (worse) regret than MC32.

| Method | n | Exact − MC32 mean regret | Paired bootstrap 95% CI | Wilcoxon p | Exact mean allocator seconds/run | MC32 mean allocator seconds/run |
|---|---:|---:|---:|---:|---:|---:|
| entropy_proportional | 5 | 0.00000 | [0.00000, 0.00000] | 1 | 0.0058 | 0.0062 |
| equal_split | 5 | 0.00000 | [0.00000, 0.00000] | 1 | 0.0054 | 0.0053 |
| global_think_heap | 5 | 0.05286 | [-0.07798, 0.22162] | 1 | 2.0023 | 0.0603 |
| per_agent_adaptive_equal_share | 5 | 0.02240 | [-0.12931, 0.17410] | 0.8125 | 1.4195 | 0.0414 |
| round_robin | 5 | 0.00000 | [0.00000, 0.00000] | 1 | 0.0055 | 0.0051 |

## Interpretation

- Both methods preserved the exact configured simulation budgets in every paired run.
- The global allocator and per-agent adaptive baseline had wide paired intervals including zero; with only five seeds, no performance conclusion is justified.
- Exact KG was substantially slower: approximately 2.00 s versus 0.060 s per global allocator run and 1.42 s versus 0.041 s for local adaptive in this environment. Exact enumeration is a useful validation reference, but is not a practical drop-in replacement at these settings.
- Fixed allocation baselines are unaffected by KG estimator choice, as expected.
- This result supports retaining MC32 for historical reproducibility while flagging its estimator noise. A future study should test larger MC sample counts (e.g. 128/256) and exact reference on a smaller set of states, then repeat at larger N before any P5 protocol change.

## Reproduction

Run `python scripts/run_phase5_kg_sensitivity.py`. Configurations: `configs/phase5/kg_sensitivity_mc32.yaml` and `configs/phase5/kg_sensitivity_exact.yaml`. Machine-readable output: `results/phase5/P5_KG_ESTIMATOR_SENSITIVITY.json`.
