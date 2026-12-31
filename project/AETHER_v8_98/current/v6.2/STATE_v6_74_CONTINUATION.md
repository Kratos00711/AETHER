# AETHER v6.74 — Continuation State

Active branch: `current/v6.2`. Latest batch: v6.73 audit + v6.74 instrumentation correction.

## Completed
- Audited all remaining resource adapters and BMPS tuning/protocol instrumentation.
- Replaced implicit zero defaults for unobserved counters with `None`.
- Added method-specific native units for greedy, Thompson, IDS/V-IDS, KG, BMPS, exact DP, and DQN variants.
- Kept VOC/BAMCP/UCT native units from v6.72 unchanged.
- Added adversarial tests for native-unit relabelling and measured-zero vs unknown semantics.

## Restrictions and evidence state
- Native work units are heterogeneous and must not be scalarized.
- Cross-family comparisons should use common end-to-end wall-clock budgets and matched seeds/worlds/hardware/software, with native counters reported separately.
- 44 targeted resource/instrumentation tests passed. Full integrated suite is not asserted unless actually run.
- No benchmark-scale or confirmatory runs, no new seeds, no gate promotions.
- G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN/not passed; G5 OPEN/incomplete; G6 NOT FROZEN.

## Next recommended work
Audit whether `inference_actions` and `posterior_mc_draws` are required fields in any remaining panel definitions; verify that aggregate records preserve phase-specific BMPS training/validation/test costs. Then independently review the end-to-end harness before any benchmark execution.
