# AETHER v6.90 — BMPS Protocol Provenance and Accounting Audit

**Date:** 2026-12-04  
**Base:** v6.89  
**Scope:** BMPS multi-option BO protocol, its v6.69 instrumentation wrapper, and compatibility with the v6.78/v6.80 pipeline contracts.

## Findings

1. **Algorithm-seed provenance was not bound to the protocol invocation.** `measure_bmps_budget_protocol` accepted a protocol `seed` independent of `ExecutionContext.algorithm_seed`. This could make the recorded context identify a different algorithm seed from the one actually used. The wrapper now requires exact equality before execution.
2. **Held-out seed-manifest provenance was caller-asserted, not checked.** The protocol deterministically derives a separate test stream from a child of `SeedSequence(seed)`, but the wrapper did not compare that stream's manifest to `ExecutionContext.test_seed_manifest_sha256`. It now derives and verifies the exact test seed manifest before returning a record. Mismatches fail closed.
3. **Premature integer coercion weakened declared-budget validation.** The wrapper converted counts with `int(...)` before the protocol could reject booleans or non-integral inputs. It now validates original values before using them for accounting. The protocol itself also rejects booleans in integer parameters and seeds.
4. **Episode computation counts were coerced silently.** The counter wrapper previously used `int(out[1])`; it now requires an integer-like non-boolean computation count and rejects malformed runner output.
5. **Phase interpretation needs careful naming.** Training, shortlist validation, and held-out test episode-evaluation durations are measured separately. The residual `tuning_seconds` includes BO proposal/GP fitting as well as seed generation, ranking and orchestration/bookkeeping; it is not a pure GP timer. This is now explicit in the record notes.
6. **Serial-use limitation remains.** Instrumentation temporarily patches module-global BMPS runner/evaluator references under a process-local lock. This does not provide safe concurrent execution for unrelated same-process threaded BMPS calls.
7. **Common pipeline integration remains incomplete.** The existing BMPS wrapper produces a dedicated aggregate `ResourceRecord`; it does not yet execute the full protocol as separately assembled `PhaseCall`s through the v6.80 common pipeline. The next implementation must preserve true phase boundaries and native counters rather than disguising one aggregate call as a complete common-pipeline integration.

## Preserved protocol semantics

- Training candidate episodes, shortlist-validation episodes, and held-out test episodes remain disjoint by generated seed partition.
- Shortlist candidates use common random numbers within the selection partition.
- The `per_candidate` versus `pooled_total` shortlist-budget ambiguity remains explicitly represented as a caller-selected variant; no interpretation is promoted as author-certain.
- GP kernel, acquisition, candidate pool, posterior feature sample count and related choices remain declared implementation variants unless author-source evidence establishes otherwise.
- The returned protocol classification remains `development_replication_not_confirmatory`.

## Changes

- Hardened BMPS protocol integer and seed validation.
- Bound the measured protocol seed to `ExecutionContext.algorithm_seed`.
- Verified the generated held-out test seed manifest against the execution context.
- Hardened episode counter output validation.
- Clarified that tuning time is residual orchestration, not GP-only time.
- Added regression tests for seed mismatch, held-out manifest mismatch, boolean budgets and strict protocol inputs.

## Validation

Focused suite:

```text
54 passed, 1 warning
```

The warning is a scikit-learn Gaussian-process kernel convergence warning in the existing small protocol test; it did not fail the suite. No benchmark-scale protocol, new confirmatory seed, confirmatory run, tuning campaign, or gate promotion was performed. Full integrated test suite remains NOT RUN / NOT VERIFIED. Isolated resource-harness timeout status from v6.89 remains unresolved.

## Remaining work

1. Refactor BMPS protocol execution to expose authentic setup, BO/tuning, candidate-training, shortlist-validation, held-out-test, and logging boundaries.
2. Integrate those phases with the v6.80 common pipeline and preserve separate counters without double-counting.
3. Add adversarial tests for callback failure, patch restoration, concurrent-call rejection/serialization, budget cap enforcement, and context/partition mismatches.
4. Only after software integration, assess resource parity and separately authorized experimental execution.

## Scientific status

No scientific claim is strengthened by this checkpoint. BMPS remains a development comparator implementation. No paper-author-code reproduction, equal-resource parity, benchmark superiority, confirmatory evidence, or gate passage is claimed.

Broader selected integration regression (BMPS + comparator pipeline assembly + bandit + VOC + BAMCP/UCT): **81 passed**, one existing sklearn GP convergence warning. Static validation: compileall passed; AST 171 Python files, zero errors; JSON 1,263 files, zero errors. These are selected suites, not the full repository test suite.
