# AETHER v6.73 — Remaining Baseline Native-Workload Semantics Audit

**Date:** 2026-12-03  
**Branch:** `current/v6.2`  
**Base:** v6.72 complete integrated workspace  
**Classification:** source-code/resource-contract audit; no benchmark runs or new seeds

## Executive finding

The v6.72 contract fixed VOC/BAMCP/UCT relabelling, but the remaining adapters did not yet expose a consistent, method-specific native-work identity. In addition, the generic `_record` helper populated several unobserved counters with zero. That conflated “measured zero” with “not instrumented”.

## Adapter audit

| Adapter | Source-grounded workload | Existing measurement | Audit finding |
|---|---|---|---|
| Greedy | exact posterior-mean arm comparison | one decision; zero MC draws | Native arm-mean evaluations should be explicit; zero MC is measured zero |
| Thompson | one Beta posterior variate per arm | scalar variate count | Distinct from IDS/V-IDS because it is one posterior sample per arm |
| IDS / V-IDS | `n_samples × number_of_arms` scalar Beta variates in `posterior_samples` | formula-derived from explicit sample request | Same draw unit between IDS and V-IDS; do not equate draws with KG evaluations or DP states |
| KG | exact one-step expected terminal-value calculation for each arm | zero MC draws | Exact arm-value evaluations are a separate native unit; implementation is myopic one-step KG |
| BMPS multi-decision | `mc_samples × arms` scalar Beta variates | formula-derived from explicit arguments | BMPS-specific posterior-arm draw unit; not interchangeable with IDS draws absent a shared estimator contract |
| BMPS episode | per-decision MC draws; action computations plus terminal STOP | derived from returned computation count and configured MC/arm dimensions | Count semantics are conditional on the current episode implementation; not an author-code reproduction claim |
| Exact DP | memoized states reported by `exact_meta_dp` | actual returned state count | Native unit should be exact-DP memoized states, not “simulations” |
| DQN training variant | environment steps reported by agent counter | actual counter delta | Native unit is environment steps; implementation remains a variant |
| DQN evaluation variant | per-episode computation decisions plus terminal STOP | derived from returned per-episode computation arrays | Separate inference-decision unit; test episodes remain a distinct evaluation count |
| VOC static/dynamic | selected leaf computations | actual returned computation count | v6.72 native unit already explicit; posterior MC draws inside nested estimator are not measured |
| BAMCP root-sampled UCT | root-sampled simulations and expanded nodes | requested simulation count plus returned node count | v6.72 unit already explicit |
| finite-horizon UCT | simulations and expanded nodes | returned simulation/node diagnostics | v6.72 unit already explicit |
| BMPS BO tuning | GP objective vectors, development episodes, MC draws | wrapper-observed episode calls and draws; objective count from result | Distinct tuning/evaluation phases are recorded, but no universal native unit across tuning methods |
| BMPS separated protocol | training episodes, shortlist validation episodes, held-out test episodes, GP evaluations | wrapper-observed counts and phase timing | Keep phase counts separate; total MC draws do not erase the distinction between training/validation/test |

## Defects and required correction

1. `_record` defaulted every absent count to `0`. This is invalid for uninstrumented fields and can make incomplete records appear measured.
2. Greedy, Thompson, IDS/V-IDS, KG, BMPS, exact DP and DQN adapters did not all declare a native work-unit label/count pair.
3. Native-unit definitions must be adapter-identity constrained, as already done for VOC/BAMCP/UCT in v6.72.
4. `inference_actions` is a semantic decision counter, not a universal compute unit. It must not be used as a cross-family scalar budget.
5. IDS/V-IDS posterior draws, KG arm evaluations, DP states, BMPS posterior draws, and DQN environment steps are heterogeneous. The cross-family common comparison remains end-to-end wall-clock with common conditions, seeds/worlds, and hardware/software fingerprints.
6. GPU/RSS values remain unknown unless measured by the isolated harness; missing is not zero.

## v6.74 implementation requirements

- Change unobserved generic counters from implicit zero to `None`.
- Explicitly populate measured zeros where the adapter genuinely measures no work of that type.
- Add native units for supported adapters and reject identity/unit/count mismatches.
- Add adversarial tests for relabelling, missing measurements, and zero-versus-unknown semantics.
- Preserve method-specific counters in output; do not create a synthetic common scalar.

## Evidence boundary

This audit reads implementation and instrumentation code only. It does not establish canonical baseline fidelity, actual resource parity, comparative performance, or gate passage. No paper-scale runs, confirmatory seeds, or gate promotions are authorized by this increment.
