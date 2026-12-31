# AETHER v6.18 — current status

- Corrected VOC pilot terminal recommendation semantics: Static VOC uses its static \(\phi\) root values; Dynamic VOC uses its dynamic \(\psi\) root values. A common posterior-expected-maximum terminal decision is also recorded as a sensitivity diagnostic.
- Added a deterministic counterexample where the two method-native terminal decisions differ; raw inputs and outputs are in `results/dev/voc_terminal_policy_audit_v6_18.json`.
- Corrected stopping-rule semantics after checking Sezener & Dayan (2020): the paper's condition is that every candidate VOC is zero. A noisy finite-MC estimate <= 0 is not equivalent. The explicit `all_zero` rule requires the deterministic quadrature backend; `nonpositive_mc` remains available only as a labelled development heuristic.
- `GaussianBanditTree.run` now records actual computations used, budget, budget exhaustion, stop rule/backend and stop diagnostic.
- Targeted VOC tests: **21 passed in 11.30s**. Compileall passed.
- Full suite: 150 tests collected; 300-second run timed out after 86 tests had reported progress. Full suite is **NOT VERIFIED**.
- This remains a restricted independent-Gaussian deterministic root-group model, not full Sezener & Dayan MCTS/search-graph reproduction. Correlated priors, stochastic transitions, rollout closure, canonical benchmark examples, tuning parity and wall-clock parity remain outstanding.
- G0 awaiting independent mathematical review; G1 not passed; G2–G5 open/incomplete; G6 not frozen. G4 remains OPEN / NOT PASSED. No confirmatory seeds generated.
- Resume from this file, `docs/Static_Dynamic_VOC_Policy_Audit_v6_18.md`, `docs/Static_Dynamic_VOC_Quadrature_Audit_v6_17.md`, `STATE.md`, `Master_Plan_v6.md`, and `governance/GATE_LEDGER.md`.
