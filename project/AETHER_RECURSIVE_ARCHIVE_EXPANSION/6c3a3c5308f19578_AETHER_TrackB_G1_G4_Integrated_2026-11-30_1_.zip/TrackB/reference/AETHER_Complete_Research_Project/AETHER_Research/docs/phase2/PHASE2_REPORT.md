# AETHER — Phase 2 completion report

**Scope completed:** a controlled one-step estimator benchmark layered on the Phase 1 T1 posterior model.

Implemented reusable posterior parameter calculations, exact conditional action values for each sampled opponent model, analytic posterior-mean action values, a paired common-random-number rollout table with retained action covariance, plug-in/nested EVPI diagnostics, a two-half replication diagnostic, posterior-predictive computational regret, and a shared CRR calculation helper with raw/operational diagnostics. The approved convention preserves raw EVPI, clips only negative finite-sample EVPI for operational CRR, rejects negative computational regret, and maps the operational zero/zero case to CRR=0 with an explicit status. The CRR convention is an engineering contract, not an empirically validated decision rule.

The measured EVPI experiment uses 200,000 posterior model draws as a numerical reference and 100 independent runs of 2,048 draws to compare finite-sample estimates. The posterior-mean baseline is now analytic, rather than estimated from the same finite sample. In this one-step setting the two-half replication average is algebraically identical to pooled nested Monte Carlo; it is not a distinct bias correction. The computational-regret pilot uses 30 independent runs per grid cell and a near-symmetric Dirichlet(1.1,1,1) prior, because the symmetric prior/payoff combination creates a three-way root tie and cannot reveal root-action selection regret. These are results for the specified one-step benchmark and seed/configuration, not general performance guarantees.

**Important limits:** exact integration of the posterior expectation of the maximum action value is not yet implemented; the EVPI reference is numerical, not analytic. The two-half replication diagnostic is not a distinct bias correction. The benchmark does not implement multi-step rollout continuation, information-gathering actions, PROBE, THINK/PROBE/ACT, multi-agent allocation, Arena-N, or Unity. No novelty or superiority claim is established.

Run:

```bash
python -m pytest -q
python scripts/run_phase2_validation.py
```

See `PHASE2_SPEC.md`, `PHASE2_VALIDATION.md`, and `PHASE2_RESULTS.json` for definitions and measured results.
