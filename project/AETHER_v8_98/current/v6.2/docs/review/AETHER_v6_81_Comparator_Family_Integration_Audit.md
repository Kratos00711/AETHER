# AETHER v6.81 — Comparator-Family Integration Audit

**Date:** 4 December 2026  
**Branch:** `current/v6.2`  
**Base:** v6.80 full integrated workspace  
**Classification:** source/API audit and integration planning only. No benchmark-scale execution, new seeds, confirmatory runs, or gate promotion.

## 1. Objective

Audit the actual comparator-family APIs and resource-accounting contracts before the first full family integration. The audit deliberately distinguishes individual algorithm calls from a complete evaluation episode and preserves all historical experiment artifacts.

## 2. Family-by-family findings

| Family | Actual execution surface inspected | Existing instrumentation status | Integration disposition |
|---|---|---|---|
| Bayesian bandit: greedy, Thompson, KG, IDS, V-IDS | `bandit_baselines.select_action`, `bandit_experiment.run_bandit_episode` | Decision-level adapters exist; the legacy episode runner has no complete phase-aware record | Suitable first family: simple sequential episode, deterministic environment reward stream, legacy semantic-equivalence oracle |
| VOC | `voc.py`, `voc_reference.py`, VOC instrumentation adapters | Decision/leaf-level counters exist; no unified benchmark episode adapter | Requires repeated computation/observation phase design and a method-specific native-work contract |
| BAMCP / UCT | `bamcp.py`, `bamcp_chain.py`, `uct_mcts.py`, search instrumentation | Search simulation/node counters exist at call level | Needs explicit distinction among planning search, environment interaction, rollout and scoring |
| BMPS | `bmps.py`, `bmps_protocol.py`, tuning/resource wrappers | Dedicated protocol wrapper captures tuning, shortlist validation and held-out test phases | Module-global patching is process-local and serial-use constrained; do not run concurrently in one interpreter without redesign |
| Exact DP | `bmps.py::exact_meta_dp`, exact-DP resource adapter | Memoized-state count is available at call level | Can be integrated as a solver phase, but must not be mislabeled as environment actions or posterior draws |
| DQN | `bmps_dqn_v663.py`, DQN instrumentation and optional requirements | Training/evaluation phase adapters exist; training phase label was repaired in v6.76 | Requires explicit setup/training/validation/test lifecycle, optional dependency and checkpoint provenance |

## 3. Cross-cutting contract findings

1. **Repeated phase names are necessary.** Sequential episodes interleave inference and environment transitions. A family adapter must be able to record multiple `inference` and `environment` intervals in one pipeline.
2. **v6.78 assembly contained a repeated-phase accounting defect.** The aggregate record stores one summed duration per phase type, but the `phase_total` check iterated over every phase occurrence. A pipeline with seven inference and seven environment intervals could therefore multiply already-aggregated phase totals and falsely reject a valid record. This was retained as an implementation finding for v6.82 repair.
3. **Native-work unit names are centrally constrained.** `ResourceRecord.validate` binds known method IDs to exact native unit labels and, for several methods, exact count fields. Family adapters must reuse those canonical labels rather than invent near-synonyms.
4. **A method-native counter is not automatically a common budget.** Posterior draws, exact arm evaluations, environment interactions, search simulations, and DP states remain distinct units. The bandit adapter reports these separately and makes no cross-method scalar equivalence claim.
5. **Measurement boundaries must reflect execution dependencies.** The bandit episode alternates decisions and observations; placing all decisions in one phase and all observations in another would change the algorithm. Repeated sequential phase intervals are the faithful representation.
6. **Unknown resource fields remain unknown.** This integration does not infer RSS, GPU memory, or GPU time. CPU is the runner's process CPU measurement, not isolated process-tree CPU.

## 4. Selection of first integration family

The Bayesian bandit family was selected for v6.82 because:
- the legacy episode implementation is compact and deterministic conditional on its seed;
- the environment reward stream is common-random-number keyed by `(seed, time, arm)`;
- all five comparators share the same episode shell;
- the exact legacy output can be used as a semantic-equivalence check;
- method-native work units are already registered in the resource contract.

This selection is an engineering sequencing decision, not a claim that bandit comparators are the strongest or most important AETHER baselines.

## 5. Scope exclusions

- No modification to P0–P11, Track A, Track B, or frozen v6.44–v6.80 evidence.
- No parameter tuning or selection.
- No seed-family creation or confirmatory access.
- No BMPS parallelization or DQN training run.
- No matched-resource parity claim.

## 6. Conclusion

The audit supports a narrow first integration of the five Bayesian bandit episode comparators. It also identified a repeated-phase aggregate-duration defect in the v6.78 assembly layer, which must be fixed before interleaved family pipelines can be accepted. See the v6.82 implementation report for the repair and integration tests.
