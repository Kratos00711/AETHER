# AETHER v6.64 — DQN fidelity and matched-resource protocol

**Date:** 2026-12-03  
**Base:** complete v6.63 integrated workspace  
**Classification:** source audit, evaluation-metric correction, protocol infrastructure and synthetic contract tests only  
**Gate:** G4 remains OPEN / NOT PASSED

## Executive result

The publicly accessible final UAI 2018 paper establishes the Bernoulli metalevel task, the arm-count/horizon/cost *range*, BMPS optimization/evaluation counts, and a 5,000,000-step DQN budget. It does not provide enough DQN implementation details to identify the authors' exact network, optimizer, replay, target-update or exploration settings. The Section 4.2 prose also does not enumerate an exact discrete cost vector. The wording about evaluating five shortlisted BMPS weight vectors over 5,000 additional episodes does not unambiguously state whether 5,000 is a total across the five candidates or a per-candidate count. These values must not be silently resolved by assumption.

v6.64 adds a strict vector-valued resource-accounting contract and corrects the DQN evaluation output so that the paper-defined variance-reduced metalevel score is reported separately from latent selected-arm value. No paper-scale training, benchmark grid, or confirmatory evaluation was run.

## 1. Source audit: what is and is not specified

Primary source: Callaway et al. (2018), *Learning to Select Computations*, UAI 2018, Section 4.2.1–4.2.3. Public PDF: https://cocosci.princeton.edu/papers/callawayLearningToSelect.pdf . The paper defines independent Beta beliefs initialized at Beta(1,1), one computation action per arm plus STOP, posterior-predictive Bernoulli updates, computation reward `-lambda`, STOP reward `max_i alpha_i/(alpha_i+beta_i)`, a 25-action horizon with final STOP, k in {2,3,4,5}, and lambda in [1e-4,1e-1]. It reports BMPS 10 iterations × 1,000 training episodes, evaluation of five best weight vectors over 5,000 additional episodes, DQN training for 5,000,000 steps, and 2,000 test episodes per cost × arm-count condition.

| Item | Source-supported statement | Unresolved / do not invent |
|---|---|---|
| Arm counts | k = 2, 3, 4, 5 | None for this dimension |
| Horizon | 25 total metalevel actions; final action STOP | None for this dimension |
| Computation cost | Range 1e-4 to 1e-1 | Exact discrete vector |
| BMPS training | 10 iterations × 1,000 episodes | Detailed BO implementation and feature-MC budget |
| BMPS shortlist | Five best weight vectors; 5,000 additional evaluation episodes | Whether 5,000 is explicitly per candidate or total across candidates |
| DQN training | 5,000,000 steps; paper notes >200,000 episodes at h=25 | Architecture, optimizer, replay, batch, target updates, exploration schedule, seeds |
| Test | 2,000 test episodes per condition | Exact seed list and pairing scheme |

### Public code search disposition

The official UAI accepted-papers page identifies the paper but its visible entry does not provide a supplementary-material link. The author GitHub repository found during the search, `fredcallaway/optimal-fixations-simple-choice`, is explicitly for the later *Fixation patterns in simple choice reflect optimal information sampling* paper and its own Julia model; it is not evidence of source-code parity for the 2018 Bernoulli multi-option DQN benchmark. It must not be substituted as the missing 2018 benchmark code.

Links:
- UAI 2018 accepted papers: https://auai.org/uai2018/accepted.php
- Author repository found, different paper/task: https://github.com/fredcallaway/optimal-fixations-simple-choice

Conclusion: the v6.63 vanilla DQN remains a transparent implementation variant. Exact author-code reproduction is not currently supportable from the inspected public source set.

## 2. DQN evaluation metric correction

The 2018 paper defines the terminal metalevel reward as the expected external reward under the current belief, `max_i alpha_i/(alpha_i+beta_i)`, explicitly to reduce reward variance. v6.63's evaluation routine instead recorded `theta[chosen] - accumulated_cost`, where `theta` is the sampled latent arm probability. This is a useful latent-world performance diagnostic and has the same expectation under the generative model, but it is not the paper's variance-reduced per-episode metalevel reward and is not a sampled Bernoulli terminal outcome. The v6.63 user-facing summary called it a “realized return”; v6.64 corrects that terminology to “latent selected-arm mean minus computation costs.”

v6.64 preserves the legacy `returns`, `mean_return`, `sd_return`, and `se_return` fields for backward compatibility, explicitly labels them as latent selected-arm mean minus cost, and adds:
- `metalevel_returns`;
- `mean_metalevel_return`;
- `sd_metalevel_return`;
- `se_metalevel_return`;
- `evaluation_score_definition = max_posterior_mean_minus_accumulated_computation_cost`.

No historical v6.63 smoke result is rewritten. Because its raw per-episode posterior score was not persisted, the new score is not retrospectively reconstructed. Future evaluations should use `mean_metalevel_return` as the source-aligned primary score and retain latent-world score as a secondary diagnostic.

## 3. Matched-resource comparison contract

New implementation: `src/aether_v6/bmps_resource_accounting_v664.py`.

The contract records a vector, not an invented scalar compute unit:
- training environment steps and episodes;
- candidate-validation episodes;
- test episodes;
- posterior Monte Carlo draws;
- GP objective evaluations;
- exact-DP states expanded;
- inference actions;
- setup, training, tuning, inference, environment, scoring and logging seconds;
- end-to-end wall seconds;
- CPU/GPU seconds and peak RSS/GPU memory;
- method, condition, test-seed block, hardware/software fingerprints and algorithm seed.

A comparison panel is eligible for review only when:
1. At least two methods have one aggregate record each for the same condition and budget mode.
2. Test episode count and test seed block match.
3. Hardware and software fingerprints match.
4. All required measurements and every capped resource dimension are present (missing values are not treated as zero).
5. All declared shared caps are satisfied.
6. Equal-wallclock panels declare a shared wall-clock cap; equal-simulation panels declare a shared inference-action cap; joint-cap panels declare both.
7. Timing components do not exceed the reported end-to-end wall time.

This is a preflight for eligibility, not proof that unlike operations (e.g. posterior draws vs DP states) are equivalent. Report at least two separate views: equal simulation/information cap and equal end-to-end wall-clock cap. Report training/tuning cost and per-decision inference cost separately; do not hide offline training cost through an unreported amortization assumption. A deployment-amortized view may be added only with an explicit number of future decisions and break-even calculation.

The common test environment should use paired latent worlds and exogenous random streams where mathematically appropriate. Record the seed-block identity and exact generator/version. For each episode, pre-generate latent arm parameters and a per-arm/per-pull uniform stream so that methods choosing different arm orders still share the same underlying potential observations for each arm-pull index. Validate that this coupling does not alter any method's marginal distribution.

## 4. Protocol freeze prerequisites

- Resolve the exact discrete lambda vector from a verified author artifact or independent reviewer decision. The log-spaced seven-value vector in v6.62 remains a proposed grid only.
- Resolve the BMPS 5,000-episode shortlist interpretation; do not assume per-candidate multiplication in final workload estimates until verified.
- Keep all DQN hyperparameters explicitly labelled as local choices until author source or qualified reviewer approval is available.
- Define a single predeclared training/tuning resource budget and common test seed block.
- Capture all resource vector fields and end-to-end timing in every method run.
- Complete the canonical baseline and G0–G5 gate requirements before G6 freeze or confirmatory execution.

## 5. Validation

- New v6.64 resource-accounting tests exercise missing-measurement handling, budget-mode requirements, shared-seed/hardware/test-count parity, caps, invalid values and timing consistency.
- v6.63 DQN tests now additionally verify the presence and finiteness of the source-aligned metalevel score.
- Tests use synthetic records and tiny test fixtures only.
- No DQN training, BMPS BO tuning, posterior-MC benchmark, exact-DP horizon-25 sweep, new benchmark condition, or confirmatory run was performed.
- Full integrated workspace test suite remains NOT RUN / NOT VERIFIED.

## 6. Gate disposition

No gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
