# Exploratory paired ablation v2 — INVALIDATED

**Status: excluded from all scientific interpretation and manuscript results.**

The first paired signal-weight ablation attempted to hold a common environment fixed across values of the allocator weight. A code review after the run found a construction error: the same latent quality and same screen signal were copied to all four projects within a root. That construction removes the cross-project heterogeneity the allocation rule is intended to rank. It can make different positive weights select identical projects for the wrong reason and does not represent the intended four-project model.

The v2 output and seed manifest are retained for auditability, but are not pooled, cited as evidence, or used to support any claim. The corrected v3 analysis generates four independent project qualities and screening outcomes within each root, shares those exact roots across all weight values, and uses a separate new seed family. v3 is the only paired parameter-ablation result reported.

Files retained:
- `results/exploratory_paired_ablation_v2.json`
- `results/exploratory_seed_manifest_v2.json`
- `confirmatory/run_exploratory_paired_v2.py`

Correction:
- `confirmatory/run_exploratory_paired_v3.py`
- `results/exploratory_seed_manifest_v3.json`
- `results/exploratory_paired_ablation_v3.json`

The v2 root family is not reused by v3. This invalidation is a post-confirmatory exploratory correction and does not alter the frozen confirmatory outcomes or ledger.
