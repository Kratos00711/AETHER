# AETHER v9.30 — Dual terminal metrics and Track B pair-aware baseline audit

**Parent:** v9.29 BMPS source-semantic fidelity audit  
**Active branch:** `current/v6.2`  
**Classification:** implementation clarification + historical comparator audit; not a confirmatory experiment.

## 1. BMPS terminal reward interface

The multi-arm Bernoulli metalevel runner previously returned the evaluator's latent selected-arm mean minus computation costs. That scalar is useful as a latent-world evaluation score, but it is not the same quantity as the posterior-expected reward available from the policy's terminal belief state.

This increment adds `terminal_reward_metrics(alpha, beta, theta)` in `src/aether_v6/bmps.py`. It selects the terminal arm using only the posterior means and reports two separate quantities for that same selected arm:

- `posterior_expected_reward`: maximum posterior mean, available from the terminal posterior.
- `latent_world_expected_reward`: true mean of the posterior-selected arm, evaluator-only and unavailable to the policy.

The helper deliberately does not generate a sampled terminal Bernoulli reward. These two expectations must not be called a realized reward. The policy-information and evaluator-only fields are explicit in the returned record. Existing `run_meta_episode` return semantics are unchanged to avoid silently changing prior experiment artifacts.

## 2. Track B pair-aware fixed baseline audit

The archived v9.17 protocol and independent-verification record were inspected. The comparator is a pair-aware fixed-prior allocation: it selects projects using registered prior stake-weighted values before screen observations; the adaptive policy uses policy-visible screen observations and stakes. Both allocate three projects and run both diagnostics per selected project, yielding six diagnostic queries per policy. Under that protocol, the registered query-cost difference is exactly zero in the paired contrast.

The v9.17 record reports N=206 fresh roots, pilot exclusion, 10,000 paired-bootstrap replicates, and an independent integrity check marked `all_passed=true`. The archived result is historical internal confirmatory evidence, not a new run in v9.30. It is Track B v4 only and explicitly does not establish BMPS, Dynamic VOC, BBRL, or external-testbed superiority.

Important limitation: the old v9.17 runner references an external workspace path (`/mnt/data/aether_work/...`). This audit did not rerun that historical runner or independently reconstruct its full execution environment. The archived protocol and verification artifacts were inspected as records; their original claims are not upgraded to fresh independent reproduction here.

## 3. Validation

Focused tests executed under the current workspace:

`PYTHONPATH=src pytest -q tests/test_bmps_dual_terminal_metrics_v930.py tests/test_bmps_fidelity_v665.py tests/test_bmps_horizon_aware_reference_v925.py tests/test_bmps_lookahead_tradeoff_v927.py`

Result: **23 passed in 1.45 seconds**.

New tests cover same-arm metric alignment, evaluator/policy information labels, tie-breaking, malformed latent vectors, and finite/range validation.

## 4. Remaining Stage 2 blockers

- BMPS paper-scale author-code reproduction and optimizer configuration remain unresolved.
- Cost-grid exactness and pooled-versus-per-candidate shortlist budget interpretation remain unresolved.
- Feature Monte Carlo decision-stability sensitivity remains required.
- Full matched resource accounting and independent source-semantic review remain pending.
- Track B v9.17 historical protocol evidence is not a substitute for a fresh independent reproduction or external validity.
- No confirmatory seed generation or new confirmatory experiment was authorized or performed in v9.30.

## 5. Gate decision

The dual-metric interface is implemented and focused tests pass. The Track B pair-aware baseline's archived protocol and independent-verification record are identified and scoped. Stage 2 is **not frozen** because the BMPS comparator and resource/statistical closure items above remain open. Stage 3 remains blocked.
