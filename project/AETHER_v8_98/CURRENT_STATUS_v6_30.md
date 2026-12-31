# AETHER v6.30 — current continuation state

**Active development line:** v6.30 (v6 lineage retained)  
**Active package path:** `current/v6.2/` (repository continuity)  
**Classification:** development only; not preregistered or confirmatory.

## Completed

- Added `train_frozen_policy_from_arm_observations` to `src/aether_v6/frozen_policy.py`. It estimates every arm mean from an independent noisy training stream and computes a frozen state-to-action policy by exact dynamic programming on those estimates.
- Added `experiments/same_world_frozen_policy_v630.py` and raw output `results/dev/same_world_frozen_policy_v6_30.json`.
- Added regression/validation tests for deterministic training and invalid inputs.
- Added `docs/Same_World_Frozen_Policy_Audit_v6_30.md`.

## Main finding

With 64 noisy training observations per arm from the same latent world, the frozen policy's mean absolute noise-free bias was 0.01246/0.00115 at depth 3 and 0.01704/0.00127 at depth 4 (correlated Gaussian / uncorrelated Uniform). Persistent adaptive UCT bias was 0.03008/0.00454 and 0.06197/0.00673, respectively. Privileged oracle bias was 0.01217/0.00056 and 0.01484/0.00054.

This suggests v6.29's cross-world transfer failure was a major factor in its poor frozen-policy result. However, the same-world frozen policy receives 64 direct observations from *every* arm, so it is an information-rich diagnostic, not a fair or deployable competitor to UCT. The comparison is not matched on information acquisition or computation.

## Validation

- Targeted suite: **52 passed** across frozen-policy, rollout decomposition, UCT, stochastic PST, bandit-tree and Gaussian-posterior regression groups.
- Full integrated suite: **NOT VERIFIED**.
- Compileall and full workspace manifest verification to be completed before release packaging.
- No confirmatory seeds, gate promotion, or posterior calibration claim.

## Gate status

G0 awaits independent review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. No confirmatory seed manifest generated.

## Next

Implement a budget-matched active-learning/frozen-policy control. Use a declared observation budget, independent training/evaluation streams, and matched computation accounting against persistent UCT. Separate policy regret from rollout-mean bias. Retain v6.29 and v6.30 as development evidence.

Historical P0–P11, Track A, Track B v4/v5 and earlier v6 outputs remain preserved.
