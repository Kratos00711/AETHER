# AETHER v6.72 continuation state

Active branch: `current/v6.2`. Two-version batch: v6.71 audit followed by v6.72 correction.

v6.71 found and documented a false-eligibility path where caller-supplied required counters could mislabel VOC computations as search simulations. v6.72 adds `native_work_unit` / `native_work_count`, known-adapter unit/counter validation, and unit-aware comparison modes.

For heterogeneous methods (VOC/BAMCP/UCT), use equal-wallclock with common resource fields; native work counters remain method-specific. Equal-simulation and joint-cap modes require a shared declared native unit and a native-work cap. Do not interpret preflight eligibility as proof of scientific equivalence.

Latest targeted test result: 41 passed. Full integrated suite NOT RUN / NOT VERIFIED. No experiments, confirmatory seeds, or gate promotions. Next: audit each comparator's native unit definitions and identify whether a defensible common decision-budget panel exists beyond equal wall-clock.
