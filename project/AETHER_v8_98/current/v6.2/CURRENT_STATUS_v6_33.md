# AETHER v6.33 — held-out UCT exploration tuning audit

**Active development line:** v6.33 (v6 lineage retained)  
**Active package path:** `current/v6.2/`  
**Classification:** development diagnostic; not preregistered or confirmatory.

## Completed

- Added `current/v6.2/experiments/uct_heldout_hyperparameter_audit_v633.py`.
- Added tests for tuning-only parameter selection, deterministic tie-breaking, empty tuning data rejection, and disjoint tuning/held-out seed ranges.
- Used 8 tuning and 16 held-out latent environments per depth/reward-model condition; evaluated all four height-1 PST state-actions.
- Compared exploration coefficients 0.5, sqrt(2), and 2.0 at a fixed budget of four rollout samples per terminal arm. LEFT fallback was fixed before tuning.
- Selection minimizes mean exact policy regret on tuning worlds only. Held-out worlds do not influence selection.
- Stored 1,152 candidate-level records and aggregate summaries in `current/v6.2/results/dev/uct_heldout_hyperparameter_audit_v6_33.json`.

## Results and interpretation

| Depth / reward model | Selected on tuning | Held-out regret (selected) | Best held-out grid value |
|---|---:|---:|---:|
| 3 / correlated Gaussian | sqrt(2) | 0.05065 | 2.0: 0.04378 |
| 3 / uncorrelated Uniform | 0.5 | 0.00482 | 0.5: 0.00482 |
| 4 / correlated Gaussian | 2.0 | 0.06637 | sqrt(2): 0.06045 |
| 4 / uncorrelated Uniform | 0.5 | 0.01094 | sqrt(2): 0.01006 |

The tuning-selected coefficient matched the lowest held-out grid mean in only one of four conditions. In the other three, a different coefficient had a lower held-out mean. This is evidence of parameter-ranking instability on this small benchmark, not evidence that held-out post-hoc winners should be selected. The selected settings must remain the tuning-only choices when reporting the held-out evaluation.

Descriptive across-world normal intervals overlap in several comparisons; 16 held-out worlds per condition and a three-value grid are not enough for a robust hyperparameter-generalization claim. Results are specific to this environment family, budget, policy extraction, and fixed LEFT fallback. Policy regret uses exact latent-world values for offline evaluation only; the oracle is not available to a deployed learner.

Each candidate receives the same number of rollout-return samples, but not necessarily the same number of internal UCT tree simulations: a terminal first transition bypasses the UCT tree. Actual tree-simulation counts, node counts and wall-clock times are recorded. Timing is machine-load dependent, and the study is not a matched primitive-operation benchmark. Tuning uses exact latent-world policy regret as an offline simulator score; this is unavailable in real deployment. No general UCT superiority claim is supported.

## Validation

- Targeted regression group: **33 passed** in 1.05 seconds.
- `compileall` for source, tests, and experiments: passed.
- Experiment generated 1,152 candidate-level records.
- Full integrated suite: **NOT VERIFIED**.
- No confirmatory seeds generated; no gate promoted; no Gaussian rollout likelihood calibration claim.

## Gate status

G0 awaits independent review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. Historical P0–P11, Track A, Track B v4/v5 and earlier v6 evidence remain preserved.

## Next

Do not tune again on this held-out split. Freeze the v6.33 tuning-selected settings for a subsequent independent replication with a new environment family/seed range, and add a genuinely matched computational-cost ledger (primitive transitions, arm observations, node expansions, memory, and wall time). Before any confirmatory run, define acceptance criteria and power/sample-size rationale. Continue treating rollout mean/likelihood calibration as a G4 blocker.
