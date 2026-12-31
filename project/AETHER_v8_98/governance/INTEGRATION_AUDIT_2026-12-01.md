# AETHER integration audit — 1 December 2026

## Scope inspected

- Complete P0–P11 + Track A v3 ZIP (1,372 entries).
- Combined Track A + Track B release ZIP (130 entries; includes Track B v4 frozen archive and execution evidence).
- Track B G1–G4 integrated ZIP (605 entries).
- Original v6 development ZIP (53 entries).
- v6.1 repair ZIP (59 entries).
- v6.2 development repair ZIP (77 entries).
- Full Audit Phase Sync Review Markdown export (661 lines).

## Reproducible software checks performed in this assembly environment

| Repository | Command | Result |
|---|---|---:|
| Main P0–P11 Python project | `python -m pytest -q` from `AETHER_Research/` | 206 passed |
| Track B G1–G4 | `PYTHONPATH=src:. python -m pytest -q -p no:cacheprovider tests` | 47 passed |
| Current v6.2 | `PYTHONPATH=src python -m pytest -q` | 56 passed |

A first v6.2 test invocation without `PYTHONPATH=src` failed collection with `ModuleNotFoundError: aether_v6`; rerunning with the repository's documented source path passed all 56 tests. This is an invocation/environment issue, not a code test failure. Keep the documented command in future reports.

## v6.2 scientific status (source-of-truth: CURRENT_STATUS_v6_2.md)

| Gate | Status | Required evidence still missing |
|---|---|---|
| G0 | Awaiting expert review | Independent human review of theorem, assumptions and oracle structure |
| G1 | Not passed | Corrected BAMCP has not demonstrated registered practical advantage over strongest matched shallow planner |
| G2 | Incomplete | Independent-world estimator calibration and uncertainty quantification |
| G3 | Not demonstrated | Allocator headroom/fairness versus equal split and fixed-prior baselines |
| G4 | Incomplete | Canonical source-level fidelity and equal tuning-budget audit |
| G5 | Incomplete | Workload-specific end-to-end latency/power feasibility |
| G6 | Not frozen | No frozen preregistration or confirmatory seed manifest |

## v6.2 calibration result: correct interpretation

The raw `bamcp_exact_dp_calibration_v6_2.json` contains a 24-instance development tuning set and an independent 24-instance development holdout. On the holdout, exploration 2.0 and 3.0 each selected exact-optimal root actions on all 24 instances at 2,048 simulations; exploration 1.0 did so on 21/24. This is a promising small-horizon diagnostic, not a general fidelity proof and not a G1 pass. It cannot justify the broad claim that BAMCP is now solved or that the full AETHER policy beats expectimax.

## Important implementation and science defects already documented in v6 history

- Initial VOC pilot leaked latent leaf values through prior means; the original pilot is retained but invalid for inference. Corrected VOC pilot is separate and development-only.
- Initial BAMCP tree expansion failed to register new nonterminal child nodes; v6.1 repaired this and added depth/expansion diagnostics. Pre-repair BAMCP pilots cannot support faithful-BAMCP claims.
- Original PROBE observation semantics were dominated by HARVEST; v6.1 introduced a paid three-trial diagnostic batch with Beta-Binomial predictive semantics. Pre-repair PROBE pilots cannot support information-acquisition claims.
- H4's process supervisor exists, but cold process startup makes short deadlines difficult; no v6 G5/H4 pass is established.
- Estimator use requires independent evaluation-world samples for computational-regret and total-regret Monte Carlo calibration; this requirement is documented in v6.2.

## Integration conclusion

The three supplied historical bundles are now assembled as separate preserved source trees alongside the current v6.2 working tree. This is a **workspace integration and governance synchronization**, not a claim that all algorithms have been merged into one executable runtime. Their environments, benchmark semantics, estimands and seeds differ; forcing them into one runtime or one pooled comparison would risk invalid inference.

## Immediate v6 work order

1. BAMCP: audit action-value backup, tree expansion, posterior-state identity, rollout policy and convergence on multiple reachable states against exact DP. Add a ladder of horizons and budgets, not only the 24-instance horizon-3 check.
2. Estimators/G2: implement an independent-world evaluation harness; compare EVPI, R_comp and total regret to exact DP on enumerated small instances; report bias, RMSE, interval coverage, calibration curves and Monte Carlo standard errors.
3. VOC: reproduce published deterministic toy calculations for Static and Dynamic VOC; verify sign conventions, terminal values and nested-sampling estimands; estimate Monte Carlo error against a high-budget reference.
4. BMPS: verify VOI1/VPI/VPI-sub/cost terms and metalevel transition semantics against the paper; compare with exact metalevel DP and meta-greedy on k=2..5, with equal tuning budgets.
5. IDS/V-IDS/KG: validate each formula on canonical Beta-Bernoulli tasks; check posterior-sample convergence and exact KG values; separate policy quality from computation cost.
6. G3: compare learned AETHER allocator to equal split, fixed-prior/stake, random-feasible and oracle diagnostic; evaluate regret reduction, fairness, minimum share and sensitivity to task heterogeneity.
7. G5/H4: use persistent workers or another realistic production architecture; measure complete end-to-end latency including inference, planning, routing, transitions, logging and fallback; report p50/p95/p99/max and timeout rate on pinned hardware.
8. Only after G0–G5 pass: independently review the preregistration, freeze source/config hashes and generate new disjoint confirmatory seeds.

No gate threshold may be relaxed after seeing results. Failed development hypotheses should be dropped or narrowed, not hidden.
