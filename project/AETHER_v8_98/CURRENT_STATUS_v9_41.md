# AETHER current status — v9.41

Active branch remains `current/v6.2`. v9.41 adds an opt-in development-only paired runner with explicit NumPy SeedSequence root/child lineage and a single cross-method registry for legacy uint32 decision-seed handoffs. The historical v9.21 runner remains unchanged.

Focused validation: 25 passed, 0 failed (v9.41 lineage tests, v9.21 paired runner tests, v9.40 RNG audit tests, and v9.38 manifest guard tests). No confirmatory seeds were generated and no experiment batch was run.

Stage 2 remains unfrozen. Stage 3 remains unauthorized. Remaining blockers include uint32 policy API boundaries, cross-episode/global collision accounting, historical transformed-seed lineage, non-runner RNG roles, manifest-bound runtime enforcement, and independent review.
