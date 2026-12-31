# BMPS depth-2 lookahead: deterministic exact-DP development check

**Status:** development/synthetic code check only. It does not approve the Stage 2 candidate or close P2.

## Fixed comparison

The script compares the active v9.26 bounded Bellman lookahead at depth 2 against the repository's exact finite-horizon Beta-Bernoulli DP reference. The test grid contains all two-arm posterior states with each alpha/beta count in `{1,2,3}`, one three-arm state, four compute costs, and remaining horizons 2 through 6: **1,640 deterministic cells**. No random generator or seed is used. The exact DP is from the same repository and is not an independent oracle implementation.

## Result

- Exact first-action agreement under the reference's deterministic tie rule: **1,586 / 1,640 (96.71%)**.
- Candidate action lies in the exact oracle's optimal-action set (ties within `1e-12` treated as equivalent): **1,588 / 1,640 (96.83%)**.
- Exact DP reports multiple tied optimal first actions in **144 cells**.
- Positive exact continuation regret: **52 cells**; mean over the grid **0.00002717**, maximum **0.00166667**.
- At exactly two remaining computations, depth 2 matched exact action and value on all cells.
- The largest observed regret occurred at low cost `0.005`, horizon 3, in near-symmetric asymmetric-count two-arm states; the depth-2 candidate selected the weaker posterior arm where exact DP selected the stronger arm.

The regret here is the exact Bellman value lost by forcing the candidate's first action and then following optimal exact continuation. It is not a measured experiment outcome or an externally validated practical effect.

## Interpretation / gate status

This provides a reproducible local software check and identifies where truncation can change decisions. It does not establish performance on the proposed benchmark distribution, resolve the task/cost/shortlist protocol ambiguity, set tie/stability criteria, establish sample size or resource parity, or supply independent review. It is not evidence of scientific acceptance. **P2 remains open** pending author/methods owner selection of the canonical candidate and benchmark grid, independent review of the oracle semantics, and protocol-linked approval.

Reproduce with `current/v6.2/tools/run_bmps_depth2_oracle_development_v944.py`; raw cell evidence is in `current/v6.2/results/dev/bmps_depth2_exact_oracle_development_v944.json`. Regression check: `test_bmps_depth2_exact_oracle_development_v944.py` (1 passed).
