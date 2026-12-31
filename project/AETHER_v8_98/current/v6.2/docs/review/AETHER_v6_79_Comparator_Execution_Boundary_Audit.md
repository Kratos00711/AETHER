# AETHER v6.79 — Comparator Execution-Boundary Audit

**Date:** 3 December 2026  
**Branch:** `current/v6.2` (active directory retained)  
**Base checkpoint:** v6.78 fail-closed pipeline assembly  
**Classification:** source-level architecture audit; no benchmark, pilot, new-seed, or confirmatory execution.

## Executive finding

The v6.78 recorder is a valid low-level sequential assembly primitive, but the active package does not contain a single canonical benchmark-runner entry point that composes setup, algorithm execution, environment interaction, validation/test evaluation, scoring, and logging for every comparator family. The 33 top-level files under `experiments/` are mostly targeted diagnostics, audits, calibration, or reanalysis scripts—not a unified benchmark execution harness. Treating them as 33 comparator runners would be a category error.

The active execution boundary is distributed across reusable algorithm modules and experiment-specific scripts. A common callback-based orchestration boundary is therefore the appropriate integration point; it must not rewrite or silently reclassify historical analysis scripts as benchmark runners.

## Scope inspected

- `experiments/*.py` (33 top-level scripts; classification by imports, entry points, and source purpose)
- `src/aether_v6/bandit_experiment.py`, `bandit_baselines.py`
- `src/aether_v6/voc_experiment.py`, `voc.py`, `voc_reference.py`
- `src/aether_v6/bamcp.py`, `bamcp_chain.py`, `uct_mcts.py`
- `src/aether_v6/bmps.py`, `bmps_protocol.py`, `bmps_tuning_instrumentation_v669.py`
- `src/aether_v6/baseline_instrumentation_v668.py`, `baseline_workload_instrumentation_v670.py`
- `src/aether_v6/pipeline_assembly_v678.py`
- runner/test entry points and project execution documentation.

## Execution-boundary map

| Family | Active algorithm / measurement surface | Integration status | Main caveat |
|---|---|---|---|
| Greedy, Thompson, IDS, V-IDS, KG | `bandit_baselines.py`; one-decision adapters in `baseline_instrumentation_v668.py` | No shared setup-to-test pipeline | Decision-call counters do not include a full repeated interaction/evaluation lifecycle |
| Static / Dynamic VOC | `voc.py`, `voc_experiment.py`; one-run adapter in `baseline_workload_instrumentation_v670.py` | No common lifecycle wrapper | Tree construction, environment/scoring and report output are outside the one-run measurement |
| BAMCP / finite-horizon UCT | `bamcp.py`, `bamcp_chain.py`, `uct_mcts.py`; search adapters in `baseline_workload_instrumentation_v670.py` | Search-call instrumentation only | Search simulations/nodes are not a full benchmark episode or pipeline |
| BMPS multi / exact DP | `bmps.py`; decision/episode adapters in `baseline_instrumentation_v668.py` | Call-level | Solver/episode call does not by itself cover protocol setup, tuning, validation, held-out test and output |
| BMPS BO / budget protocol | `bmps_tuning_instrumentation_v669.py`, `bmps_protocol.py` | Dedicated protocol wrapper exists | Global monkeypatching is only guarded among instrumented calls; retain serial controlled-use constraint |
| DQN variant | `bmps_dqn_v663.py`; training/evaluation adapters | Separate phase adapters | Not a canonical author-code reproduction; training and evaluation need one joined lifecycle record |
| Experiment scripts | 33 top-level diagnostics / audit / calibration / reanalysis scripts | Not canonical comparator runners | No common runner contract to retrofit uniformly; historical scripts must remain intact |

## Findings

### F79-1 — The 33-script count is not a runner count

The v6.77 inventory established 33 top-level Python files under `experiments/`, but their names and imports show a mix of UCT audits, IDS numerical checks, VOC calibration, predictive-value analyses, frozen-policy transfer, and budget-matched analysis. They are not 33 independent end-to-end comparator benchmark launchers.

**Impact:** A mechanical bulk edit of all 33 files would create false integration claims and risk contaminating historical evidence.

### F79-2 — Comparator execution is distributed across algorithm APIs

The actual callable surfaces are in `bandit_baselines`, `voc`, `bamcp`/`uct_mcts`, `bmps`, and the DQN variant. Existing instrumentation adapters measure a single method decision, search, episode, training operation, or selected BMPS protocol. They do not establish full pipeline coverage around those calls.

**Impact:** Integration should occur at the benchmark orchestration boundary using caller-supplied phase callbacks, not by pretending a method-level adapter is the whole experiment.

### F79-3 — No complete canonical lifecycle declaration exists

The v6.78 assembler accepts a caller-specified required phase set. There is no active machine-readable contract that declares a per-family phase plan, which phases are optional, where test episodes are counted, or which native-work counters belong to which phase.

**Impact:** Different callers could assemble records with different coverage while both appear structurally valid.

### F79-4 — Returned native counters need post-execution extraction

Many method counters are available only after a call returns (e.g. UCT diagnostics, VOC `computations_used`, exact-DP state count, DQN training-step deltas). The v6.78 `PipelineRecorder.run_phase` accepts counter values before invoking the callback, which is inconvenient for faithful output-derived instrumentation.

**Impact:** A canonical wrapper needs a result-to-measurement extractor evaluated after the phase call, while preserving the exact phase timing interval.

### F79-5 — Failure semantics must not create a successful partial record

If a phase raises, the pipeline must propagate the exception and must not emit a complete assembled record. A future partial-failure diagnostic may be useful, but it must be explicitly typed as incomplete and ineligible for parity comparisons.

### F79-6 — Resource scopes remain distinct

In-process `process_time` is process CPU time, while isolated subprocess accounting is direct-child CPU or sampled process-tree RSS depending on the measurement path. The common runner must label its in-process CPU scope and must not fill memory/GPU fields without actual measurement.

## v6.79 disposition

Audit only. No benchmark runs, seeds, confirmatory data, or gate changes. v6.80 should add a canonical callback-based comparator pipeline runner that executes ordered phase specifications, extracts counters from returned outputs, assembles one fail-closed `ResourceRecord`, and preserves method-specific native units. It should leave the 33 diagnostic scripts and historical results untouched.
