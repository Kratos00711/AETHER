# P9 final confirmatory execution report

**Run index:** `results/phase9/P9_RUN_INDEX.json`  
**Usage ledger:** `results/phase9/P9_TEST_SEED_USAGE.json`  
**P8 freeze tag:** `prereg-freeze`  
**Final E3 amendment tag:** `p9-amendment-e3-v2`  
**P9 amendment commit:** `c7299c6f6c5161652835984280017f322e322f67`  
**Master plan SHA-256:** `c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6`

## Execution provenance

- E1 and E2 completed from the P8 freeze commit.
- Original E3 attempt: interrupted at the 300-second command limit; no result output; original E3 roots permanently retired.
- E3 amendment 1: stopped before output after correcting an unnecessary N=4/N=16 sample-size inflation; its roots permanently retired.
- E3 amendment 2: completed using fresh seed-family entropy `2026112931`, with historical P5 precision-qualified seed counts N4=30, N16=30, N64=117, N256=40; 30 seeds/N in the equal-wall-clock comparison.
- E4–E7 completed once using their untouched P8-frozen streams.
- All seven final result files are hash-bound in `P9_RUN_INDEX.json`; all have `seed_role=confirmatory_test`.
- Abandoned E3 attempts are retained in the usage ledger and run index; no retired stream was replayed.

## Primary outcomes

| Hypothesis | Outcome | Interpretation |
|---|---|---|
| H1 — EVPI estimator tolerance | Fail | 0.01 normalized RMSE tolerance missed at every M={4,8,16,32,64}. |
| H2 — THINK non-inferiority | Fail | Simulation use is lower, but the one-sided 95% upper bound exceeds δ=0.02. |
| H3 — global shared allocator | Fail | Equal split has lower regret at N=16,64,256; N=4 inconclusive; no significant advantage-growth slope. |
| H4 — PROBE | Fail | No established T1 improvement over ACT/IDS and epsilon criterion vs exact DP not met; Arena-N normalized reward CIs include zero. |
| H5 — CRR predictive index | Fail | Held-out Spearman ρ=-0.250, 95% CI [-0.439,-0.046], below 0.60. |

## Additional findings

- E6: λ=0.90 forgetting reduces cumulative normalized regret relative to no forgetting in all four synthetic shift regimes after Holm correction. BOCPD alarm detection is zero at the registered threshold.
- E7: no monotonic reduction in regret across posterior sample counts M={4,8,16,32,64}.
- B8 exact-DP calibration is reported, but is not an independent second BAMCP implementation.

## Interpretation

P9 is complete as an execution phase, not as a set of successful hypotheses.
The negative outcomes are retained without post-hoc threshold changes, seed
replacement, or outcome-based exclusions. See P10 for cross-phase analysis and
P11 for related-work and publication-positioning review.
