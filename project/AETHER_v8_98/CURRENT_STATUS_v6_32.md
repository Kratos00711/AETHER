# AETHER v6.32 — current continuation state

**Active development line:** v6.32 (v6 lineage retained)  
**Active package path:** `current/v6.2/`  
**Classification:** development diagnostic; not preregistered or confirmatory.

## Completed

- Added `src/aether_v6/uct_policy_extraction.py` with explicit LEFT/RIGHT/seeded-random fallback policies and state-coverage diagnostics.
- Added `tests/test_uct_policy_extraction_v632.py`.
- Added `experiments/uct_policy_extraction_audit_v632.py` and raw results `results/dev/uct_policy_extraction_audit_v6_32.json`.
- Audited depths 3/4, correlated Gaussian and uncorrelated Uniform, six independent latent worlds per condition, all four height-1 frontier state-actions, 3 exploration coefficients and 3 fallback variants.

## Main finding

Fallback choice had negligible aggregate effect because almost all reachable states were visited. Exploration coefficient mattered more: at depth-4 correlated Gaussian, mean policy regret was 0.13909, 0.08515, and 0.07237 for exploration 0.5, sqrt(2), and 2.0 respectively. No coefficient is selected as globally best; condition-specific ranking and small sample prevent that conclusion. This does not resolve rollout-return bias or Gaussian likelihood calibration.

## Validation

- v6.32 new tests: 3 passed.
- Compile check: passed.
- Full integrated suite: NOT VERIFIED.
- No confirmatory seed manifest, gate promotion, or posterior calibration claim.

## Gate status

G0 awaits independent review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. No confirmatory seeds generated.

## Next

Separate tuning and held-out evaluation for exploration/fallback settings; expand independent worlds; compare matched primitive operations and end-to-end runtime. Preserve all v6.27–v6.31 diagnostic evidence unchanged.

Historical P0–P11, Track A, Track B v4/v5 and earlier v6 outputs remain preserved.
