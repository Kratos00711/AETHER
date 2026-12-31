# AETHER v6.37 — nested UCT precision audit

Active v6 development line; package path remains `current/v6.2/`. A larger development replication was run with 48 independent latent worlds and 8 independent search streams per world, preserving the v6.35 coefficient grid and LEFT fallback. No retuning or confirmatory seed freeze occurred.

- 18,432 candidate records and 4,608 world/replicate aggregates.
- 5,000-draw world-cluster bootstrap intervals and paired-world coefficient contrasts.
- Correlated-Gaussian regret lower at c=2.0 in both depths; Uniform coefficient contrasts remain uncertain and descriptive.
- Correlated-Gaussian policy disagreement declined across tested c values; Uniform disagreement remained around 47–48%.
- Precision planning used v6.35 worst observed world-mean SD and targeted ~0.013 half-width; depth-4 correlated c=0.5 observed ~0.01335.
- Policy maps were not serialized, so world-level regret/disagreement correlation remains unavailable.
- Targeted tests and compileall only; full integrated suite NOT VERIFIED.
- G0 independent review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seeds.

See `docs/UCT_Nested_Precision_Audit_v6_37.md` and the two v6.37 JSON outputs under `results/dev/`.
