# AETHER v7.12–v7.14 — Repeatability, Lifecycle Coverage, and Comparator Eligibility

**Date:** 2026-12-04  
**Active branch:** `current/v6.2`  
**Base:** v7.11 full workspace; historical Track A Git metadata retained  
**Classification:** software/infrastructure verification only; not confirmatory evidence

## Executive summary

This batch adds a versioned, checksummed result envelope to spawn-isolated comparator execution; repeated-run determinism checks for Bayesian greedy bandit and Exact-DP fixtures; an explicit seven-family lifecycle phase-coverage registry; and a fail-closed pairwise comparator eligibility evaluator.

The eligibility evaluator does not turn heterogeneous native work counters into a common scalar. For equal-simulation and joint-cap comparisons, different native units require an explicitly shared cost-model identifier. All comparisons require the same objective identifier, evaluation unit, held-out world manifest and budget mode. Equal-wall-clock comparisons additionally require matching hardware and wall-clock measurement provenance.

## v7.12 — Repeatability and worker-result integrity

`isolated_family_runner_v706.py` now wraps successful child results in schema `aether.spawn-result.v1`. The envelope contains serialized output bytes, a SHA-256 digest for those bytes, the resource-record mapping, and a canonical-JSON SHA-256 digest for the record. The parent validates schema and both digests before deserializing output or constructing the `ResourceRecord`.

Added repeated spawn-run checks for:
- Bayesian greedy bandit: output, native unit/count and inference-action count;
- Exact DP: decision output and native unit/count.

These are deterministic development fixtures, not evidence that every algorithm/configuration is bitwise deterministic. DQN GPU/CUDA determinism remains untested.

## v7.13 — Lifecycle phase-coverage declaration

Added `LIFECYCLE_COVERAGE` and `lifecycle_coverage_for()` in `comparator_eligibility_v714.py`. The registry explicitly records each adapter's measurement scope and declared required/optional phases:

| Family | Scope | Required phases | Optional phases |
|---|---|---|---|
| Bandit | Decision episode | setup, inference, environment, scoring, test | — |
| VOC | Planner episode | setup, inference, environment, scoring | — |
| BMPS | Multi-stage protocol | tuning, training, validation, test | — |
| BAMCP | Search call | setup, inference, scoring | — |
| UCT | Search call | setup, inference, scoring | — |
| Exact DP | Solver call | inference | — |
| DQN | Training + held-out evaluation | training, test | setup, logging |

This registry is a declaration of the existing adapter contracts, not a claim that every family has a full train/validation/test lifecycle. Search-call and solver-call families remain narrower scopes. The registry intentionally exposes those differences instead of silently filling missing phases with zero.

## v7.14 — Pairwise objective/resource eligibility

Added `ComparatorEligibilitySpec`, `ComparatorEligibilityResult`, and `assess_pairwise_eligibility()`.

A pair is ineligible when objective, evaluation unit, held-out world manifest or budget mode differs. For equal-simulation/joint-cap comparisons, heterogeneous native units require a shared explicit cost-model ID. For equal-wall-clock comparisons, hardware fingerprint and wall-clock measurement method must match. Missing required wall-clock provenance is rejected during spec validation.

This is an eligibility preflight, not proof that a selected cost model is scientifically valid. Any cost model must be justified independently and preregistered before confirmatory comparisons.

## Validation

- New repeatability/envelope/eligibility/lifecycle tests: **10 passed**.
- Existing spawn family/isolation regression: **13 passed**.
- Combined targeted run: **23 passed in 29.64 seconds**.
- Python compileall: passed.
- AST parse: 185 Python files, zero errors.
- JSON parse: 1,269 files, zero errors.
- Full integrated test suite: **not rerun in this batch; NOT VERIFIED for v7.14**.
- No benchmark-scale or confirmatory experiments, new confirmatory seeds, tuning campaign, independent human review, or gate promotion.

## Preservation

The v7.11 archive is the immediate preservation baseline. Release construction compares all prior non-cache paths and SHA-256 contents; only documented disposable `__pycache__`, `.pytest_cache`, and `.pyc` artifacts may be excluded. Historical Track A `.git` metadata is retained and is not pruned. The release manifest delta records additions, modifications and removals explicitly. No unexplained prior-path deletion is permitted.

## Scientific status

Spawn repeatability, result-envelope integrity and eligibility preflight are software/infrastructure checks only. They do not establish baseline author-code fidelity, cross-method common-objective validity, resource parity, confirmatory performance, or independent review. Heterogeneous native work remains heterogeneous unless a separately justified cost model is supplied.

Gates unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.
