# AETHER Track B v4 — preregistration and analysis plan

**Status:** frozen for confirmatory execution; G1–G5 development gates passed within their stated scopes.
**Classification:** confirmatory design and seed allocation frozen; no confirmatory outcomes have been collected.
**Review:** AI-assisted technical preparation only. Independent domain-expert review remains an author-owned requirement before submission.

## 1. Scope and claims

The v4 study tests multi-step computation in a synthetic complementary-diagnostic environment and posterior-conditioned allocation across four projects under a fixed shared query budget. It does not test external validity on real agents, production systems, or external datasets. Prior v1–v3 Track B results remain historical and are not pooled with v4. The v4 track is independent and its development results are not confirmatory evidence.

## 2. Definitions

- `V_BA`: optimal Bayes-adaptive expected terminal reward under the finite query budget.
- `V_PI`: expected terminal reward with perfect information about latent quality and diagnostic bits.
- `EVPI = V_PI - V_BA`.
- `R_comp(π) = V_BA - V_π`, for a declared finite-computation policy `π`.
- `R_total(π) = V_PI - V_π = EVPI + R_comp(π)` under the same prior and payoff scale.
- Normalized decision reward is terminal parity accuracy in [0,1]. Multi-project return is stake-weighted mean terminal accuracy.
- Net utility subtracts 0.03 per query unit in the H2 stopping comparison.

## 3. Testbed and frozen methods

Use the v4 complementary diagnostic-chain environment in `docs/design_v4.md`, with screen gate, two parity diagnostics, `q_high=0.99`, `q_low=0.51`, screen sensitivity/specificity 0.95, four known project stakes, total shared budget 10, and dynamic allocator signal blend `w=0.5` selected on development tuning roots. H4 wall-clock timing includes root generation, controller/allocator operations, allocated diagnostic state transitions, and terminal scoring.

## 4. Hypotheses and gate decisions

### H1 / G1 — multi-step necessity

The full-horizon exact metalevel planner improves normalized terminal reward over both B1 and depth-2 expectimax by at least 0.02. Both paired root-bootstrap 95% CI lower bounds must exceed zero.

### Estimator validity / G2

At 100 independent replications and M=2048 episodes per replication, the bootstrap upper 95% RMSE bound for each of `V_BA`, `EVPI`, `R_comp(B1)`, and `R_total(B1)` is at most 0.025; decomposition closure is at most 1e-12.

### Oracle headroom / G3

The latent-quality oracle improves macro-normalized return over equal split by at least 0.01, with paired 95% root-bootstrap lower bound above zero. This is an upper-bound diagnostic, not a deployable algorithm.

### Baseline parity / G4

The restricted included comparator set is B1, exact depth-d expectimax, fixed prior allocator, equal split, posterior-conditioned dynamic allocator and oracle diagnostic. Tuning/held-out roots are disjoint; all tunable methods use the same normalized return metric. BMPS, dynamic VOC, canonical IDS and independent BAMCP remain excluded and are not approximated under those names.

### Primary confirmatory family / G5

- **H2 (non-inferiority):** adaptive stopping minus the best fixed-query-budget baseline has lower 95% confidence bound greater than -0.02 and uses fewer query units on average.
- **H3 (superiority):** posterior-conditioned dynamic allocator minus equal split at equal 10-query budget has point estimate at least +0.01 and lower 95% confidence bound above zero.
- **H4 (superiority under time cap):** same comparison under a common 10 ms per-episode end-to-end cap has point estimate at least +0.01 and lower 95% confidence bound above zero; both methods must satisfy p95 latency under the cap.

H2/H3/H4 form the primary family. Apply Holm step-down correction to one-sided p-values at familywise alpha 0.05. The G5 planning calculation uses conservative one-sided Bonferroni alpha 0.05/3.

## 5. Confirmatory sample sizes

Use 64 primary roots per G1, G3, H2 and H3/H4 condition, plus 7 reserve roots (71 registered roots per condition, approximately 10% reserve). Use 100 independent G2 Monte Carlo replications, each with M=2048, plus 11 reserve replications (111 registered replications). These exceed the paired development-based 80%-power requirements: G1 11 roots, H2 48, H3 6, H4 6. G4 remains a 16-root tuning / 16-root held-out parity audit. No sample-size reduction is permitted after freeze.

## 6. Tuning and baselines

Depth-d tuning candidates are d∈{1,2,3}; allocator signal weights are {0,0.5,1}. The development-tuned values are d=3 and w=0.5. Fixed B1, equal split and fixed prior methods have no free hyperparameters. Oracle is a diagnostic only. No excluded literature method is represented by a proxy.

## 7. Seeds, common random numbers and ledger

Confirmatory seed material is recorded in `configs/confirmatory_seed_manifest_v4.json`; its one-shot use ledger is `configs/seed_use_ledger_v4.json`. The manifest is generated only after this preregistration and the G1–G5 development outcomes are fixed. Seeds are generated with OS-backed cryptographic randomness and screened against all legacy Track B JSON seed values and every v4 development root. Each condition's root IDs and primary/reserve roles are fixed in the manifest. The integrity report records the counts, disjointness checks, and manifest hashes.

Paired methods share the same latent root and screening observations. The terminal reward for the parity task is integrated analytically conditional on the latent root; actual diagnostic transitions are executed in the end-to-end timing benchmark.

Every confirmatory root begins `unused` in the one-shot ledger. The ledger consumes a root ID once only; a second use is an error. Reserve roots may be used only after a primary root is retired under the interruption rule. A consumption event records timestamp and run/chunk identifier. No confirmatory root has been consumed as of this freeze.

## 8. Chunking and interruption

Run in deterministic chunks of 8 roots. Checkpoint after each chunk and append a root-use record. If interrupted before any outcome in a chunk is written or inspected, resume the same chunk. If any outcome from a chunk was observed, retire all roots in that chunk and draw replacements from the reserve block; record the deviation. Never silently reuse a consumed or inspected root.

## 9. Analysis

Use paired root-level differences. Report mean, paired bootstrap 95% interval (10,000 resamples), paired-root standard deviation, one-sided test statistics, and Holm-adjusted p-values. Use the exact v4 G2 values as calibration targets. Use the G5 predeclared compute price and time cap. Keep all exploratory analyses separate from confirmatory results.

## 10. Reporting rules

Report all registered hypotheses regardless of direction. No change to margins, metric definitions, root counts, baselines, or exclusion rules after freeze. No claim of external validity, superiority over excluded methods, real-world performance, or state-of-the-art status is permitted from this synthetic study alone.

## 11. Exploratory analyses

Non-parity follow-up tasks, different screen reliabilities, alternative compute prices, more than four projects, unequal diagnostic costs, and any external benchmark are exploratory unless separately preregistered.

## 12. Deviations and author-owned items

Any deviation is recorded with date, reason, affected roots, and whether outcome inspection preceded the change. Human expert review, author/affiliation/funding/conflict declarations, institutional AI-use approval, IP/release permissions, and target-venue formatting remain author-owned. No such approval or review is claimed completed here.
