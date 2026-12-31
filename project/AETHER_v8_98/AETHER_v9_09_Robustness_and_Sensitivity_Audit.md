# AETHER v9.09 — Robustness and Sensitivity Audit

## Scope
This version implements reusable, transparent robustness diagnostics for paired benchmark outputs and revalidates the frozen v9.08 experiment matrix. It does **not** execute the BEB/BFS3 confirmatory matrix and does not make performance claims.

## 16 completed tasks
1. Added strict paired-observation validation.
2. Added deterministic paired percentile bootstrap intervals.
3. Added explicit bootstrap seed and resample-count recording.
4. Added leave-one-pair-out influence analysis.
5. Added sign-stability diagnostics.
6. Added median absolute deviation outlier flags.
7. Prohibited automatic outlier deletion.
8. Added runtime coefficient-of-variation summaries.
9. Added wall-time summary validation.
10. Added CPU-time summary validation.
11. Added sampled-RSS summary validation with measurement caveat.
12. Added strict missing-pair rejection without imputation.
13. Added named-contrast sensitivity-grid generation.
14. Rehashed all experiment and prior artifact bindings in the 12-condition v9.08 matrix.
15. Added regression coverage for invalid inputs, determinism, influence, missingness, and measurement semantics.
16. Compiled the new module and ran focused BBRL regression tests.

## Validation
- New v9.09 tests: 19 passed.
- Focused BBRL regression: 524 passed, 932 deselected.
- `compileall`: passed.
- Matrix identity audit: 24/24 artifact bindings hash-match across 12 conditions.

## Interpretation policy
- Bootstrap intervals, MAD flags, and leave-one-out diagnostics are sensitivity/descriptive tools only.
- They do not replace the registered confirmatory procedure.
- The S3 variance-versus-standard-deviation notation and one-sided direction ambiguity remain unresolved.
- Outlier flags are never an automatic exclusion rule.
- Missing paired observations fail closed; no imputation is performed.
- Sampled RSS remains a process-tree sampling estimate, not an OS-exact high-water mark.
- Wall time, CPU time, and memory do not create a shared algorithm-independent work unit.

## Experiment status
The v9.08 matrix still contains 12 planned conditions at 500 MDPs per condition. The 24 input/prior artifact bindings were reverified. No BEB/BFS3 confirmatory condition was executed in v9.09. The 500-MDP RandomAgent smoke remains infrastructure-only.

## Active branch
`current/v6.2`
