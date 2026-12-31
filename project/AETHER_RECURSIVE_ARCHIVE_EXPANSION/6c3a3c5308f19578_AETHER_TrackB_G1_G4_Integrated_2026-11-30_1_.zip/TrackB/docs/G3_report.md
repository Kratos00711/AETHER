# G3 — Allocator headroom report (development pilot)

**Status: NOT PASSED / diagnostic pilot only.**

## Predeclared gate
`delta_head = 0.01` normalized aggregate regret, oracle marginal-value allocator versus equal split at equal total simulation budget; paired root-cluster 95% CI must exclude zero favorably. This margin was written in `gate_spec.md` before the pilot.

## Executed pilot
- Six heterogeneous Stateful Arena-Deep agents (different horizons, priors, stakes, action costs, and reward scales).
- Twelve existing development roots; no confirmatory roots.
- Root-action regret curves evaluated at M={1,2,4,8,16} simulations per agent, using exact DP action values as the oracle quality measure.
- Equal split: 16 simulations per agent, total 96.
- Oracle allocator: greedily purchased the measured marginal regret-reduction increments using exact per-agent marginal values, under the same total budget.
- Paired root bootstrap: 10,000 replicates.

## Result
Saved in `results/trackB/dev/g3_headroom_pilot.json`:
- Mean equal-split minus oracle regret: **0.000000**.
- Paired 95% bootstrap CI: **[0.000000, 0.000000]**.
- Positive roots: **0/12**.

## Interpretation and limitation
The root-action regret curves were flat: the MCTS-selected root action was already optimal under exact DP at the tested budgets for these pilot cells. Thus this pilot exposes no measurable allocation headroom. It does **not** establish that no allocator can help in the full sequential/multi-agent setting: the pilot only measures initial root-action regret, uses a small development subset, and does not evaluate full-episode regret or asynchronous deadlines. It is not a G3 pass and not evidence for TB-H3/TB-H4.

The appropriate conclusion is that the present pilot design is insufficiently discriminating for G3. A proper redesign would need state/agent instances where compute-budget response curves are measurably distinct before running the gate. Since G1 also remains failed, no confirmatory allocation study is authorized by the research design.
