# AETHER v6.29 — current continuation state

**Active development line:** v6.29 (v6 lineage retained)  
**Active package path:** `current/v6.2/` (repository continuity)  
**Classification:** development only; not preregistered or confirmatory.

## Completed

- Added `src/aether_v6/frozen_policy.py`: exact training-world optimal action labels, state-wise majority frozen policy, and noise/noise-free held-out rollout evaluation.
- Added `experiments/frozen_policy_transfer_v629.py` and raw rows at `current/v6.2/results/dev/frozen_policy_transfer_v6_29.json`.
- Added `tests/test_frozen_policy_v629.py`.
- Added `current/v6.2/docs/Frozen_Policy_Transfer_Audit_v6_29.md`.

## Main development finding

A state-wise majority continuation policy trained on 64 independent latent worlds transfers poorly to 16 disjoint held-out worlds. Mean absolute bias vs exact Q*: correlated Gaussian depth 3: 0.15904 frozen vs 0.02199 adaptive UCT; depth 4: 0.44103 vs 0.04980. Uncorrelated Uniform depth 3: 0.00968 vs 0.00413; depth 4: 0.01293 vs 0.00671. The oracle is privileged and diagnostic only. This is a pilot with one policy-training replicate per condition; it does not isolate UCT adaptation causally or establish general superiority.

## Validation

- Targeted suite: **19 passed**.
- Compileall: completed for package before packaging.
- Full integrated suite: **NOT VERIFIED**.
- No confirmatory seeds, gate promotion, or posterior calibration claim.

## Gate status

G0 awaits independent review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. No confirmatory seed manifest generated.

## Next

Run a same-latent-world train/evaluation split: train a policy from independent training observations in each latent evaluation world, freeze it, and evaluate on disjoint transition/reward streams. This separates poor cross-world transfer from within-world policy learning/adaptation. Preserve v6.29 as a negative transfer result.

Historical P0–P11, Track A, Track B v4/v5 and all earlier v6 outputs remain preserved.
