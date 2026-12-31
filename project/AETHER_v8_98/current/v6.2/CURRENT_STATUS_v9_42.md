# AETHER current status — v9.42

- Active development branch: `current/v6.2`.
- Latest release: v9.42 manifest-bound RNG service primitive.
- Service validates a frozen manifest through the v9.38 guard and issues role-matched child NumPy generators while recording manifest/protocol hashes and SeedSequence lineage.
- Supported roles: environment, potential_outcomes, policy, optimizer, bootstrap, diagnostic, evaluation, validation, test.
- The service is not yet integrated into all launchers or every RNG callsite.
- Stage 2 remains open; Stage 3 is not authorized.
- No confirmatory seeds were generated and no experiments were run.
- Independent review remains pending.
