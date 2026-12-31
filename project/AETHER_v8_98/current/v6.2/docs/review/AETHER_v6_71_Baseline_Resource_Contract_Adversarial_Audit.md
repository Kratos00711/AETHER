# AETHER v6.71 — Baseline Resource-Contract Adversarial Audit

Date: 2026-12-03  
Base: v6.70 full integrated workspace  
Scope: resource semantics, native-work-unit provenance, and cross-method eligibility.

## Executive finding

The v6.70 resource schema correctly stores distinct counters for VOC computations, BAMCP/UCT simulations, and expanded nodes. However, the matched-comparison preflight accepts caller-selected required fields without validating that those fields have the same operational meaning for every method.

A deterministic synthetic adversarial check constructed records named `voc_static`, `bamcp_root_sampled_uct`, and `finite_horizon_uct`, assigned all three `search_simulations=100` and `search_nodes_expanded=20`, and passed those fields as required. The current v6.70 preflight returned `ELIGIBLE_FOR_REVIEW`. That is a false eligibility result: the VOC adapter records selected leaf computations in `inference_actions`, not search simulations; a caller can therefore mislabel a VOC count as a simulation count and pass the preflight.

This does not show that a real benchmark result is wrong. It identifies a contract-level failure mode in synthetic comparison validation.

## Findings

1. **Native-unit semantics are not machine-enforced.** `ResourceRecord` stores numeric counters but no paired unit identifier/count.
2. **Caller-selected field lists can create false parity.** `audit_matched_comparison` validates presence and caps, not semantic identity of native work units.
3. **Equal-wall-clock comparisons can remain heterogeneous.** These should compare shared elapsed-time/resource dimensions and report each method's native counters without pretending those counters are interchangeable.
4. **Equal-simulation comparisons need a stricter domain.** They should be eligible only when every method declares the same native-work-unit label and count, with an explicit shared native-work cap.
5. **Joint-cap comparisons inherit both requirements.** They need a common native unit/count plus a shared wall-clock cap.
6. **GPU unavailability remains correctly represented as missing.** No GPU measurements were fabricated in this audit.

## Required v6.72 correction

- Add optional `native_work_unit` and `native_work_count` to each resource record, validated as an all-or-none pair.
- Add a shared `native_work_count` cap.
- For `equal_simulation`, require one identical non-empty native-work-unit label across methods and a shared native-work-count cap.
- For `joint_cap`, require the same native-unit condition and both native-work and wall-clock caps.
- For `equal_wallclock`, allow unlike native units, retain their per-method labels/counts in the report, and compare only common declared resource dimensions.
- Update synthetic tests so VOC uses `voc_leaf_computations`, BAMCP uses `bamcp_root_simulations`, and finite-horizon UCT uses `finite_horizon_uct_simulations`.

## Scope and non-claims

This audit uses synthetic records only. It does not establish actual resource parity, canonical baseline fidelity, algorithmic equivalence, a benchmark result, or any AETHER scientific claim. It launches no simulations, tuning, confirmatory seeds, or paper-scale experiments.

## Gate state

No gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
