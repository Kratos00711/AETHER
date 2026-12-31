# AETHER v9.17 — Four-panel execution preflight

**Date:** 2026-12-06  
**Parent:** v9.16 complete master archive  
**Active line:** `current/v6.2`  
**Classification:** non-confirmatory execution preflight and compatibility decision  
**User request:** run and compare the four panels shown in the supplied experimental-design image.

## Executive result

The available environment was inspected and targeted implementation tests were executed. The environment passed all selected checks (61 tests total). This does **not** constitute a head-to-head performance comparison and no performance estimates, confidence intervals, ranks, or superiority claims were generated.

A scientifically valid four-panel comparison cannot currently be executed as one experiment. The panels are separate benchmark-native tasks, and the current source audit documents unresolved adapter/fidelity gates. The user request authorizes attempting the work, but it does not make incompatible methods comparable or waive the protocol's semantic, power, and resource-accounting requirements.

## Environment and test execution

- Python: 3.13.5
- NumPy: 2.3.5
- SciPy: 1.17.0
- pandas: 2.2.3
- scikit-learn: 1.8.0
- pytest: 9.0.2

Commands executed from `AETHER_v8_98/current/v6.2`:

```bash
pytest -q tests/test_bmps.py tests/test_bmps_fidelity_v665.py tests/test_voc.py tests/test_voc_quadrature_reference_v617.py tests/test_bbrl_native_smoke_v902.py tests/test_bbrl_native_smoke_v903.py
```

Result: **51 passed in 12.20s**.

From `publication/v9_13_independent_scientific_audit`:

```bash
python -m pytest -q test_independent_audit.py
```

Result: **10 passed in 0.96s**.

Combined selected checks: **61 passed, 0 failed**. These are test-suite checks of implementation behavior and audit invariants, not a common held-out evaluation of the four methods.

## Panel-by-panel execution decision

| Panel | What exists | What was run here | Head-to-head result? | Decision |
|---|---|---|---|---|
| Track B | Corrected Track B v4 and pair-aware fixed-prior analysis artifacts; prior 64-root contrast is exploratory | No fresh confirmatory roots; no new Track B effect estimate | No | Requires blinded variance/power analysis, fresh disjoint seeds, frozen N and analysis before confirmatory execution |
| BMPS | Bernoulli metalevel implementation, fidelity/protocol tests and development artifacts | BMPS unit/fidelity tests passed; no paper-scale full grid or AETHER-vs-BMPS held-out evaluation | No | Requires final approval of candidate cost grid/shortlist variants, complete tuning protocol, matched adapter and test manifest |
| Dynamic VOC | Restricted independent-Gaussian tree implementation and numerical reference | Restricted VOC unit/reference tests passed; no full canonical MCTS graph adapter | No | No-go for canonical Dynamic VOC comparison until graph, dependency, transition, rollout/closure, and native stopping semantics are implemented and audited |
| BBRL | Source/provenance, native pipeline, pilot and audit components | BBRL native smoke tests passed; no selected task-family confirmatory matrix | No | Requires task/method/license selection, common AETHER adapter, independent semantic review, and blinded power analysis |

## Why no cross-panel ranking is reported

- Track B is a four-project shared-query allocation task with its own terminal parity reward.
- BMPS is a Beta/Bernoulli metalevel computation-selection problem with a distinct horizon, legal action set, and metalevel return.
- The retained Dynamic VOC code is not the full MCTS search-graph method described by the target paper.
- BBRL is a candidate external Bayesian-RL testbed whose exact task, baseline set, and common adapter are not yet frozen.

Using the same numeric budget across these different problems would not create equal treatment. Any resulting ranking would conflate task definitions, action semantics, reward scales, and resource counters.

## Data integrity and scope

- No new confirmatory seeds were generated.
- No historical seed manifest or result file was modified.
- No held-out data were opened or re-used for tuning.
- No experiment was silently substituted with a smoke test.
- No results from historical exploratory runs were re-labelled as confirmatory.
- No gate promotion or paper superiority claim is authorized by this report.

## Next admissible sequence

1. Freeze the Track B confirmatory sample size through a blinded variance-only pilot or justified power analysis; then run the fresh paired Track B comparison.
2. Resolve BMPS protocol ambiguities and complete the benchmark-native AETHER adapter review before its held-out grid.
3. Implement and validate the full Dynamic VOC-native MCTS graph adapter before any canonical comparison.
4. Select and freeze one BBRL task/baseline family and obtain semantic review before external-testbed execution.

## Final status

**Execution preflight: PASS (61 selected tests). Four-panel comparative experiment: NOT RUN.** This is a fidelity-preserving stop, not a finding that AETHER wins or loses. The v9.16 protocol candidate remains prospective and must be formally frozen with its remaining design choices before confirmatory seed generation.
