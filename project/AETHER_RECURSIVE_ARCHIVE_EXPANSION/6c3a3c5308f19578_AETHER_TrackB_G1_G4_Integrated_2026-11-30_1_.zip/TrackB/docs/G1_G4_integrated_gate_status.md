# AETHER Track B — integrated G1–G4 gate status

**Date:** 30 November 2026  
**Evidence class:** development-only. No confirmatory roots or runs have been generated or consumed.

## Gate matrix

| Gate | Outcome | Scope of outcome |
|---|---|---|
| G1 — computation necessity | **NOT PASSED; closed no-go for current testbed/method** | Posterior-sampled planner failed the predeclared improvement requirement against tuned expectimax; small exact instances are already solved by depth-1 expectimax. |
| G2 — estimator calibration | **PASSED, narrowly scoped** | Exact-small-instance estimator calibration for V_BA, V_PI, EVPI and B1-relative R_comp at M=256; no planner-specific R_comp or large-instance reference-bias certification. |
| G3 — allocator headroom | **PASSED, development oracle diagnostic** | Privileged latent-world oracle allocation beats equal split by >0.01 normalized return on the declared six-agent family. Does not validate a learned allocator. |
| G4 — baseline fidelity/parity | **NOT PASSED overall** | Restricted implemented core set has a common tuning audit; BMPS, dynamic VOC, canonical IDS and independent BAMCP remain excluded. |
| G5 — runtime/power feasibility | Not run in this work block | Remains open. |
| G6 — preregistration/freeze | Blocked | No confirmatory seed manifest or freeze. |

## What G3 adds

The earlier G3 pilots used either root-action regret or an estimated rollout-count curve. The G3 v2 gate instead evaluated exact conditional policy values over complete episode outcome trees and used 64 independent root clusters with nested latent-world draws. It met the prewritten margin and interval criterion. This establishes that heterogeneous agents in the declared synthetic family have some oracle allocation headroom. It is not evidence that a deployable estimated allocator captures that headroom.

## What G4 adds

The G4 v2 audit now documents the implemented methods and tests, source-based exclusions, a common tuning/evaluation split, identical candidate counts for tunable core methods, a shared metric, and a per-method compute cap. The restricted tuning audit is reproducible. The full comparator suite is still incomplete, so G4 remains not passed.

## Combined research implication

G1 failure blocks the intended confirmatory Track B claim that additional simulation planning is necessary and improves on tuned expectimax. G2 supports the decomposition estimator only on exact small instances. G3 demonstrates an oracle headroom condition in one synthetic multi-agent family, but this does not repair G1 or demonstrate learned allocation. G4's exclusions limit literature-baseline comparisons. The paper must preserve these distinctions and cannot claim that Track B's full decision-rule study is ready for confirmatory execution.

## Reproducibility

- G3 runner: `scripts/run_g3_exact_oracle_v2.py`
- G3 raw result: `results/trackB/dev/g3_exact_oracle_v2.json`
- G3 report: `docs/G3_report_v2.md`
- G4 runner: `scripts/run_g4_tuning_parity_v2.py`
- G4 raw result: `results/trackB/dev/g4_tuning_parity_v2.json`
- G4 fidelity register: `docs/baseline_fidelity_v4.md`
- G4 tuning audit: `docs/tuning_audit_v4.md`
- Gate specifications and pre-run designs: `gate_spec.md`
- Seed history: `configs/trackB/development_seed_roots.json`
- TrackB-local tests: 47 passed.
