# AETHER v9.32 — BMPS shortlist-budget variants

## Purpose

Implement and test both interpretations retained by the v9.31 source audit. This is protocol engineering only; no confirmatory seeds or benchmark experiments were run.

## Implemented variants

The existing `run_bmps_multi_paper_protocol` already exposed `selection_budget_mode` with `per_candidate` and `pooled_total`. v9.32 adds explicit regression tests for the accounting semantics and common-random-number behavior.

- **Per-candidate interpretation:** `selection_episodes=5000`, `selection_top_k=5` gives 5,000 selection episodes per candidate and 25,000 candidate-episode evaluations.
- **Pooled-total interpretation:** `selection_episodes=5000`, `selection_top_k=5` gives 1,000 episodes per candidate and 5,000 candidate-episode evaluations total. The implementation requires equal integer allocation.

Both variants use the same selection episode seed set for each shortlisted candidate (common random numbers), while train, selection, and test partitions remain disjoint under the existing protocol implementation.

## Validation

Focused tests: **3 passed**. They verify per-candidate and pooled episode counts, candidate-common selection seeds, total runner-call accounting, and rejection of a pooled budget that cannot be divided evenly.

These are deterministic fake-runner protocol tests. They do not validate BMPS performance, optimizer fidelity, the original authors' intended shortlist interpretation, or computational parity.

## Decision and limitations

Retain per-candidate 5,000 as the primary operational interpretation and pooled-total 5,000 as a sensitivity variant, consistent with v9.31. This remains a declared replication choice, not a canonical fact established by the paper. No confirmatory seeds were generated. Stage 2 remains unfrozen.
