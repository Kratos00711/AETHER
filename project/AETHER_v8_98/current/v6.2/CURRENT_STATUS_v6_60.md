# AETHER v6.60 — Current Status

**Increment:** Canonical baseline fidelity and master-plan coverage audit  
**Date:** 3 December 2026

## Deliverables
- `docs/review/AETHER_v6_60_Canonical_Baseline_Fidelity_Audit.md`: role-specific comparator audit, exact scopes, deviations, acceptance checklist and G4 decision.
- `docs/review/AETHER_v6_60_Baseline_Fidelity_Contract.json`: machine-readable comparator contracts and non-overclaim constraints.
- `tests/test_baseline_contract_v660.py`: guards against universal-leaderboard claims, KG multi-step overclaim, and canonical-UCT scope inflation.
- Fixed `src/aether_v6/ids_high_precision_reference.py` to enforce its documented 2–5 arm and Beta-shape >= 0.5 domain; updated boundary tests.
- Appended v6.60 notes to `docs/Baseline_Fidelity_Register.md`, `Master_Plan_v6.md`, and the governance gate ledger.

## Audit conclusions
- BMPS: canonical task features and horizon repair exist; paper protocol is encoded but full grid and paper-scale replication are not complete.
- Static VOC(phi): correlated-Gaussian stochastic-PST groundwork and UCT rollout integration exist; rollout non-stationarity/calibration and paper-scale benchmark remain open.
- Dynamic VOC(psi): validated only in a restricted independent-Gaussian root-group setting; not integrated as a full stochastic search-graph baseline.
- IDS/V-IDS: restricted independent Beta-Bernoulli specializations with numerical reference checks; policy-level canonical replication and matched budgets remain open.
- KG: exact one-step independent Beta-Bernoulli specialization; not a multi-step planner.
- BAMCP: child-node expansion repaired and tiny exact-DP calibration exists; source-level fidelity remains under review; G1 not passed.
- Generic finite-MDP UCT and hierarchical-UCB remain diagnostic only, not canonical Gaussian VOC UCT.
- No universal leaderboard is permitted across information acquisition, computation selection and Bayes-adaptive planning.

## Validation
- Baseline contract + high-precision IDS tests: 13 passed.
- IDS/V-IDS/KG regression group: 32 passed.
- BMPS regression group: 22 passed (one sklearn GP kernel convergence warning in the smoke test).
- VOC + BAMCP regression group: 31 passed.
- **Total selected comparator tests: 98 passed across four batches.**
- Python compilation for `src`, `tests`, and `experiments`: passed.
- An initial combined test invocation exceeded the 300-second limit; subsequent separated comparator groups passed. Full integrated suite remains **NOT RUN / NOT VERIFIED**.

## Gate state — unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.

No environments, worlds, UCT searches, evaluation episodes, policy tuning, seeds, or confirmatory runs were generated. No exploration coefficient changed. No gate was promoted.
