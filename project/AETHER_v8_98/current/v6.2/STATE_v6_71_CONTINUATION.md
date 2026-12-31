# AETHER v6.71 continuation state

Active branch: `current/v6.2`. Base: full v6.70 workspace.

v6.71 is an adversarial audit-only increment. It found that `audit_matched_comparison` could accept caller-supplied `search_simulations` for a `voc_static` record even though the VOC adapter's native unit is selected leaf computations. The issue is demonstrated with synthetic records and documented in `docs/review/AETHER_v6_71_Baseline_Resource_Contract_Adversarial_Audit.md`.

Next required increment: v6.72 adds validated `native_work_unit` / `native_work_count` fields, requires same-unit semantics for equal-simulation and joint-cap panels, and permits heterogeneous native units only for common-resource comparisons such as equal wall-clock. No experiments, seeds, or gates are authorized by this audit.
