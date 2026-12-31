# AETHER v9.15 — Dynamic VOC and BMPS head-to-head feasibility audit

**Date:** 2026-12-06  
**Base:** complete v9.14 master archive  
**Classification:** source/code compatibility audit; no comparative performance experiment executed  
**Decision:** NO-GO for a superiority experiment on the existing Track B v4 benchmark without new method-faithful adapters.

## Executive result

The requested three-way experiment (AETHER vs. Dynamic VOC vs. BMPS) cannot be run fairly by simply passing all three implementations the same Track B inputs. The methods do not currently share a benchmark interface or solve the same formal decision problem:

- Track B v4 is a four-project shared-query allocation benchmark with a complementary screen-plus-two-diagnostic structure and a specific terminal parity reward.
- The retained Dynamic VOC implementation is a restricted independent-Gaussian leaf/root-group tree special case. Its audit explicitly excludes correlated leaf priors, stochastic transitions, rollout/UCT closures, general MCTS graphs, the canonical paper benchmark, and equal-wall-clock/tuning parity.
- BMPS is a feature-linear metalevel policy for Bernoulli computation-selection tasks. Its canonical multi-option benchmark has a distinct Beta/Bernoulli belief state, `k=2..5`, total horizon `h=25`, and a cost grid in the range `10^-4..10^-1`.

Giving these methods identical numeric budgets while changing their state spaces, observations, actions, reward definitions, or computation semantics would not constitute equal treatment. It would compare different tasks, not methods.

## Evidence inspected in the v9.14 archive

### Track B v4 task

The integrated v9.14 manuscript defines a designed positive-control benchmark:
- Four independent projects share a query budget.
- A project uses a latent quality class and a complementary pair of diagnostic bits.
- The first screen predicts whether subsequent diagnostics are worth acquiring.
- Terminal parity reward remains at chance until both diagnostic bits are observed.
- The dynamic allocation versus pair-aware fixed-prior comparison is exploratory; the reported 64-root contrast is `+0.03018`, 95% bootstrap interval `[0.01893, 0.04178]`.
- The manuscript explicitly says BMPS and Dynamic VOC are not implemented as faithful Track B comparators and makes no superiority claim.

### Dynamic VOC implementation

The retained `src/aether_v6/voc.py` and `voc_reference.py` support a restricted Gaussian-tree case. The deterministic reference assumes independent Gaussian leaf posteriors, Gaussian observation noise, and a deterministic partition into root groups. The v6.17/v6.18 audits explicitly state that the implementation does not reproduce correlated priors, stochastic transitions, rollout closures, general search graphs, or the complete Sezener–Dayan MCTS method. Fixed-budget and paper-style stopping policies are separate; noisy nonpositive Monte Carlo estimates are not a faithful substitute for the population zero-VOC stopping condition.

**Conclusion:** the retained implementation can support numerical checks and development experiments on its restricted Gaussian tree, but cannot be labelled a full Dynamic VOC reproduction or a canonical head-to-head comparator.

### BMPS implementation

The retained BMPS implementation and protocol audits describe the Bernoulli metalevel task and feature-linear policy. The paper-scale protocol requires `k=2..5`, `h=25` (at most 24 computation actions plus STOP), ten BO iterations with 1,000 training episodes each, five shortlisted candidates, 5,000 additional selection episodes (with an unresolved per-candidate vs pooled-total interpretation retained as two variants), and 2,000 held-out test episodes per condition. The exact discrete cost grid and some BO settings are not source-specified; these are explicitly declared implementation choices.

The v6.65–v6.66 audits state that no paper-scale BO grid, shortlist, 2,000-episode full test grid, 5M-step DQN, full horizon-25 exact-DP sweep, or measured matched-resource benchmark had been run. The v6.90 audit still classifies BMPS as a development comparator and says no benchmark superiority, paper-author-code reproduction, equal-resource parity, or confirmatory evidence is claimed.

**Conclusion:** a BMPS-native benchmark can be run as its own evaluation, but the archive does not establish a completed, paper-scale BMPS run or a Track B-compatible BMPS adapter.

## Why "same budget" alone is insufficient

A valid comparison must align more than the nominal number of queries:
1. Same underlying decision problem, latent-world distribution, prior, observations, and terminal reward.
2. Same legal computation/action set and stopping semantics.
3. Same total decision horizon, including mandatory STOP/prediction actions where the reference defines them.
4. Same tuning/validation/test separation and comparable tuning opportunities.
5. Same held-out worlds and paired randomization where possible.
6. Separate resource panels for equal native work, equal wall-clock, and joint caps. Unlike counters must not be collapsed into an invented scalar.
7. Predeclared primary estimand, seed manifest, exclusions, and statistical analysis before confirmatory seeds are generated.

The existing implementations do not meet these common-task conditions on Track B v4.

## Recommended experiment architecture

Do not force one synthetic "universal" task. Use two benchmark-native panels and retain Track B as a separate positive-control panel.

### Panel A — BMPS-native Bernoulli metalevel benchmark

Implement an AETHER adapter whose state, actions, terminal reward, and horizon exactly match the canonical Bernoulli metalevel task. Compare:
- AETHER adapter;
- BMPS feature-linear policy with the declared BO variant and both shortlist-budget interpretations;
- source-supported fixed/random/oracle or exact-DP references where feasible.

Use identical task instances, priors, cost conditions, test seeds, and per-episode computation caps. Keep tuning and held-out test streams disjoint. Clearly distinguish the source-reported protocol from implementation choices.

### Panel B — Dynamic-VOC-native MCTS benchmark

Implement AETHER's allocation rule on the same search graph and posterior state used by a faithful Dynamic VOC implementation. The benchmark must include the relevant graph dependencies, correlated priors, stochastic transitions, and rollout/closure semantics if required by the canonical reference. Compare:
- AETHER adapter;
- Dynamic VOC with method-native decision and stopping rules;
- suitable static VOC/UCT and other reference policies.

Use matched graph instances and held-out seeds. Report both equal-computation and equal-wall-clock panels. Until these structures are supported, only label experiments as restricted Gaussian-tree development comparisons.

### Panel C — Track B v4 positive-control benchmark

Keep the existing Track B benchmark and pair-aware fixed-prior baseline unchanged as a separate panel. A new comparator may enter only after an independent semantic audit proves that it solves the same Track B task without changing its objective or receiving extra latent information. Any adaptation must be documented as a benchmark-specific adaptation, not as a canonical reproduction of the original method.

## Current experiment decision

**No head-to-head performance experiment was launched in this v9.15 increment.** This is intentional: running a mismatched proxy would create a misleading result and could contaminate the manuscript's evidence record. No new seeds, scores, confidence intervals, runtime claims, or superiority claims are produced here.

## Required gates before execution

- [ ] Formal AETHER-to-BMPS benchmark adapter specification and independent semantic review.
- [ ] Formal AETHER-to-Dynamic-VOC search-graph adapter specification and independent semantic review.
- [ ] Freeze common task instances, priors, observations, rewards, action legality, and horizon.
- [ ] Freeze matched tuning/validation/test budgets and seed manifests.
- [ ] Freeze separate native-work, wall-clock, and joint-cap resource panels.
- [ ] Validate all methods on deterministic toy cases and exact references where available.
- [ ] Run a small non-confirmatory smoke test and inspect resource/accounting records.
- [ ] Preregister the primary estimand and statistical analysis before confirmatory execution.
- [ ] Run confirmatory held-out experiments only after all above gates pass.

## Final interpretation

The archive supports the statement that AETHER has an exploratory advantage over the pair-aware fixed-prior comparator on the existing Track B corrected dataset. It does **not** support a claim that AETHER is superior to Dynamic VOC or BMPS. The correct next step is to implement and audit benchmark-native adapters, then run separate fair panels. The no-go decision here protects the validity of the comparison; it is not evidence that AETHER loses.
