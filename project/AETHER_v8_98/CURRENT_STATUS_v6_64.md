# AETHER v6.64 — Current Status

**Increment:** BMPS/DQN source-fidelity audit, DQN score reporting correction, and matched-resource accounting contract.
**Date:** 3 December 2026.
**Base:** complete v6.63 integrated workspace.

## Deliverables
- `src/aether_v6/bmps_resource_accounting_v664.py`: strict vector-valued resource records, shared caps, common test-seed/hardware/software parity checks, missing-measurement rejection, and equal-simulation/equal-wallclock/joint-cap preflight.
- `src/aether_v6/bmps_dqn_v663.py`: preserves the historical latent selected-arm metric and additionally reports the paper-defined posterior-expected metalevel score.
- `tests/test_bmps_resource_accounting_v664.py`: synthetic contract tests.
- `tests/test_bmps_dqn_v663.py`: extended evaluation metric checks.
- `docs/review/AETHER_v6_64_DQN_Fidelity_and_Matched_Resource_Protocol.md`: source audit and resource protocol.
- `docs/review/AETHER_v6_64_Source_Protocol_Facts.json`: machine-readable source facts and unresolved fields.

## Source findings
- The paper reports k=2..5, horizon 25 total actions (24 computations), lambda range 1e-4..1e-1, BMPS 10 x 1,000 training episodes, five shortlisted weights with 5,000 additional evaluation episodes, DQN 5,000,000 training steps, and 2,000 test episodes per condition.
- The exact discrete cost vector is not enumerated in the inspected main-text prose.
- The 5,000 BMPS shortlist-episode wording does not unambiguously resolve per-candidate versus total in the inspected prose.
- The main text does not uniquely specify DQN architecture, optimizer, replay, target-update or exploration settings. The v6.63 DQN remains a transparent variant, not exact author-code reproduction. Its prior “realized return” label is corrected: the legacy metric is latent selected-arm mean minus costs, not a sampled Bernoulli terminal reward.
- The visible author GitHub repository found is for a different later simple-choice/fixation paper, not the 2018 Bernoulli multi-option benchmark.

## Validation
- Active BMPS/DQN/DP targeted suite: **57 passed**, one existing scikit-learn GP convergence warning.
- Python compilation: passed for active `src/aether_v6` and `tests`.
- JSON validation: passed.
- Full integrated workspace suite: NOT RUN / NOT VERIFIED.
- No paper-scale DQN training, BMPS tuning, full-grid evaluation, h=25 DP sweep, new benchmark experiment, confirmatory seeds or confirmatory runs.

## Gate state — unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
