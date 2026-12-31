# G4 report v4 — comparator fidelity and tuning parity

**Decision: PASSED (restricted comparator set).**

## Included methods

B1 one-step metareasoning, exact depth-d expectimax, fixed prior allocation, equal split, posterior-conditioned dynamic allocation, and oracle upper-bound diagnostic. Each method has an executable definition and focused correctness tests. The controller receives a `PublicAllocationState`; latent project qualities are held in the evaluator and are not part of the planner API.

BMPS, dynamic VOC, canonical IDS and independent BAMCP remain explicitly excluded under the previously documented scope reduction. No proxy is presented under one of those names.

## Tuning protocol

Sixteen roots were used for tuning and a disjoint set of sixteen for held-out evaluation. All tunable methods used the same normalized terminal-return metric. The depth candidate set was `{1,2,3}`; the allocator signal-weight set was `{0,0.5,1}`. The selected configurations were depth 3 and signal weight 0.5. Tuning completed far below the 120-second per-method limit.

## Held-out results

| Method | Held-out mean normalized return |
|---|---:|
| B1 | 0.50000 |
| Depth-2 expectimax | 0.50000 |
| Depth-3 expectimax | 0.71020 |
| Fixed prior allocation | 0.66301 |
| Equal split | 0.62867 |
| Dynamic allocation | 0.71444 |
| Oracle diagnostic | 0.71444 |

The oracle is not a deployable competitor. G4 is a fidelity/tuning-parity gate, not a superiority claim. The dynamic allocator used in the G5 comparisons is the selected signal-weight 0.5 configuration.
