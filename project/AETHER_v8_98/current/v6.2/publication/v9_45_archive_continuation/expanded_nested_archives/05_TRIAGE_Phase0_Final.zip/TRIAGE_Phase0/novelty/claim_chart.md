# C1–C6 prior-art claim chart

**Audit date:** 27 November 2026. The machine-readable CSV contains five distinct main-text-reviewed papers per claim, the exact sections examined, source identifiers, differences and bounded verdicts. It intentionally uses only `OVERLAP` and `PARTIAL`; no `NO MATCH FOUND` verdict is justified by a bounded search.

| Claim | Proposed claim | Audit verdict | Closest lines of prior work | Distinction still to test |
|---|---|---|---|---|
| C1 | Compute Reducibility Ratio | PARTIAL | MCTS value of computation, planning metareasoning, partial EVPI estimation | Whether this particular ratio measures two cleanly separable losses and predicts useful compute decisions. |
| C2 | Joint EVPI and finite-compute selection-regret estimator | OVERLAP / PARTIAL | Partial-EVPI Monte Carlo estimators, bias/sample-size analysis, KG and MCTS VOC | Whether a coupled estimator is demonstrably better validated and calibrated against an exact planning oracle. |
| C3 | Decomposition-aware THINK router | PARTIAL | Dynamic MCTS VOC, metareasoning, KG, learned real-time planning budgets and anytime POMDP certificates | Whether the EVPI-versus-selection-regret split changes stop decisions and improves the regret/compute curve. |
| C4 | Shared budget across independent agents | PARTIAL | Multi-agent metareasoning, decentralized task allocation, MCTS tree/ensemble resource allocation | Whether allocation across independent agents with separate opponent posteriors and asynchronous decision deadlines adds value beyond existing schedulers. |
| C5 | PROBE action from reusable EVPI reduction | HIGH OVERLAP | IDS, BAMCP, active sensing, Bayesian opponent-aware Monte Carlo planning | Only a narrowly specified reuse-weighted index may differ; direct comparisons may show no incremental value. |
| C6 | Pilot CRR predicts savings on held-out regimes | PARTIAL | State-dependent planning-budget gates, dynamic simulation allocation and VOC | Whether CRR predicts held-out savings beyond entropy, action gap, standard uncertainty and learned gate features. |

## Interpretation

C1 and C2 must be grounded in exact estimator targets, not labels. C3 and C4 are integration/application claims, not broad new concepts. C5 should be treated as high risk and may be dropped. C6 is a predictive empirical hypothesis. None is established as novel, and all claims can fail their experiments.

The detailed per-reference differences and reviewed source sections are in `claim_chart.csv`; source summaries and limits are in `reading_log.md`; exact search strings are in `search_log.csv`.
