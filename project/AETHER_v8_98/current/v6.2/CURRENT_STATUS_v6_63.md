# AETHER v6.63 — Current Status

**Increment:** BMPS DQN baseline variant and exact-DP small-instance resource feasibility  
**Date:** 3 December 2026

## Deliverables
- `current/v6.2/src/aether_v6/bmps_dqn_v663.py`: transparent vanilla DQN variant for the Callaway Bernoulli metalevel MDP; PyTorch optional.
- `current/v6.2/src/aether_v6/bmps_dp_resource_probe_v663.py`: bounded small-instance exact-DP resource probe.
- `current/v6.2/tests/test_bmps_dqn_v663.py`: DQN state, action-mask, train/evaluate smoke and configuration tests.
- `current/v6.2/tests/test_bmps_dp_resource_probe_v663.py`: bounded probe regression.
- `current/v6.2/results/dev/bmps_dqn_smoke_v663.json`: one-condition, one-seed, 5,000-step DQN development smoke.
- `current/v6.2/results/dev/bmps_exact_dp_resource_probe_v663.json`: k=2..5, h=4/6/8 resource measurements.
- `current/v6.2/docs/review/AETHER_v6_63_DQN_Baseline_and_Exact_DP_Feasibility.md`: source-grounded fidelity limitations and results.
- `current/v6.2/requirements-dqn-optional.txt`: optional PyTorch dependency.

## Results and interpretation
- Callaway et al. report DQN training for 5,000,000 steps and 2,000 test episodes per cost × arm-count condition. Main-text details do not uniquely specify network/replay/optimizer hyperparameters. v6.63 is therefore an explicit DQN variant, not exact author-code reproduction.
- DQN smoke: k=2, h=6, cost=0.01, 5,000 training steps, 500 evaluation episodes, one seed. Mean realized return 0.587924, SE 0.011727; exact-DP value 0.590833. Development smoke only; no convergence or equivalence claim.
- Exact DP small probe: maximum case k=5/h=8 visited 19,448 memoized states, 0.2366 s and 3,570,872 bytes Python-traced peak. Does not establish h=25 feasibility.

## Validation
- New tests: 10 passed.
- Combined focused BMPS/DQN/DP batch: 28 passed in 3.47s.
- Python compilation passed.
- Full integrated workspace suite NOT RUN / NOT VERIFIED.

## Gate state — unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.

No paper-scale DQN training, h=25 DP sweep, full BMPS grid, confirmatory seeds or confirmatory experiments were run.
