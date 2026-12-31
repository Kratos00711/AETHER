# AETHER v6.66 — BMPS execution protocol and resource-parity preflight

**Classification:** non-executing engineering preflight and synthetic contract tests.
**Base:** complete v6.65 integrated workspace.

## 1. Source facts versus declared choices

The inspected Callaway et al. (2018) Section 4.2 text supports k=2..5, h=25 total metalevel actions, a computation-cost range of 1e-4..1e-1, ten BO iterations with 1,000 training episodes each, five shortlisted weight vectors, 5,000 additional selection episodes, and 2,000 test episodes per condition. It does not enumerate the exact discrete cost vector. The inspected wording does not resolve whether 5,000 selection episodes means per candidate or pooled across all five candidates.

The earlier operational runner used 5,000 selection episodes per candidate, producing 25,000 candidate-episode evaluations. v6.66 retains that as a declared variant and adds an equal-allocation pooled-total sensitivity variant: 1,000 episodes per candidate and 5,000 candidate-episode evaluations overall. Neither interpretation is asserted as source truth. Both reuse a common selection seed block across shortlisted candidates.

## 2. Reproducible BO implementation variant

The runner now records its actual GP/EI settings: Constant × Matérn(2.5) + WhiteKernel(1e-5), normalized targets, one optimizer restart, EI with xi=0.001, 512 uniformly sampled unit-cube candidates per BO iteration, three uniform initial proposals, stick-breaking simplex mapping, and an explicit seed-stream policy. These settings are a named AETHER replication variant, not author-reported settings. The variant is serialized in every run result.

## 3. Candidate cost grid

The seven-point log-spaced candidate grid remains 1e-4, 3.1623e-4, 1e-3, 3.1623e-3, 1e-2, 3.1623e-2, 1e-1. It is labelled as a proposed grid inside the source-reported range, not the paper's exact values. It is not frozen for execution.

## 4. Workload bracket

For 4 arm counts × 7 candidate costs = 28 conditions:

| Selection interpretation | Training episodes | Shortlist candidate-episode evaluations | Test episodes | Total episodes / condition | Total episodes / grid |
|---|---:|---:|---:|---:|---:|
| 5,000 per candidate | 10,000 | 25,000 | 2,000 | 37,000 | 1,036,000 |
| 5,000 pooled total (equal allocation) | 10,000 | 5,000 | 2,000 | 17,000 | 476,000 |

These are nominal episode counts, not runtime estimates. Actual per-episode feature computations and MC draws depend on policy stopping behavior.

## 5. Resource parity hardening

The matched-resource auditor now requires SHA-256 identities for both the exact test-seed manifest and evaluation-world manifest, in addition to common condition, budget mode, test-episode count, hardware/software fingerprints, explicit resource caps, and vector-valued measurements. Missing values remain missing, never zero. Equal-simulation, equal-wallclock and joint-cap comparisons remain separate panels. Unlike resource units are not scalarized.

The new checks are contract tests on synthetic records. No actual method has yet produced a measured resource vector.

## 6. Validation and non-actions

The new pooled/per-candidate budget tests, BO variant validation, seed/world manifest parity tests, and existing BMPS/resource regressions are development software tests only. No paper-scale BO, shortlist selection, 2,000-episode test grid, 5M-step DQN, h=25 exact DP, matched-resource benchmark, confirmatory seed generation, or confirmatory experiment was run.

## 7. Remaining blockers

- exact discrete cost vector needs source evidence or independent reviewer approval of a declared candidate grid;
- shortlist ambiguity needs independent resolution or both variants retained in a preregistered sensitivity design;
- BO settings are not author settings;
- h=25 exact-DP feasibility and complete applicable comparator implementations remain unproven;
- resource parity has only synthetic tests, not measured runs;
- independent review and all required gate approvals remain outstanding.

Gate state is unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
