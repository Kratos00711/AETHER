# AETHER v8.05–v8.08 — Deep Integration Batch

## Scope
This batch integrates the independent Python tabular reference agents with the v8.01 request envelope, adds explicit per-decision resource accounting, expands paired analysis to multiple metrics with Holm adjustment, and adds hash-pinned reproduction manifests.

## v8.05 — Reference execution adapter
- One case adapter for BEB-KN, SBOSS and BFS3/FSSS.
- Validates model tensors through the existing `DirichletTabularPosterior` implementation.
- Runs one planning decision with deterministic seed handoff where the algorithm accepts a seed.
- Captures selected action, planner diagnostics, wall and process CPU time, posterior fingerprint and method-specific counters.
- Computes **one-step posterior-mean reward regret only**. It is not discounted policy regret, Bayes regret or a horizon-level outcome.
- Emits a v8.01-compatible response envelope and checks request/case identity.

## v8.06 — Resource accounting
- Uses wall time and process CPU time as separately named common metrics.
- Makes budget unit and scope explicit.
- Classifies budget overruns post hoc; it does not interrupt or hard-timeout a planner call.
- Does not equate method-specific counters (VI iterations, posterior row samples, FSSS nodes) across algorithms.
- Wall-clock comparisons still require pinned hardware/software and repeated measurements.

## v8.07 — Multi-metric paired panel
- Aligns all metrics by case ID, seed and budget.
- Rejects duplicate or missing pair identities.
- Computes deterministic paired-bootstrap intervals and exact sign tests.
- Orients effect signs so positive means candidate better according to the declared direction.
- Applies Holm step-down adjustment across the metric family.
- Remains development analysis, not confirmatory inference.

## v8.08 — Reproduction package
- Hashes configuration, case set, seed schedule and result artifacts.
- Captures Python implementation/version and platform.
- Verifies artifact paths remain within the supplied artifact root, including symlink resolution.
- Compares independent run manifest identities without claiming output equivalence from manifest equality alone.

## Validation and evidence limits
The tests use synthetic tabular fixtures and local artifacts. They validate integration mechanics, not scientific benchmark reproduction. The Python reference agents remain independent implementations derived from published descriptions. No BBRL upstream C++ source was acquired or executed in this batch. No native parity, matched-budget scientific ranking, confirmatory inference or gate promotion is claimed.
