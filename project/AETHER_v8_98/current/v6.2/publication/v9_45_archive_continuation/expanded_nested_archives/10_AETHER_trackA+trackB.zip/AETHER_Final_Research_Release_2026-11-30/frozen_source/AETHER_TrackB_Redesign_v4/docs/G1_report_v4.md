# G1 report v4 — multi-step computation necessity

**Decision: PASSED (development gate).**

## Design

The candidate is the exact finite-horizon metalevel Bellman planner with a three-query horizon. The diagnostic interface requires a screen/setup query, then two diagnostic queries. The terminal reward is parity-decision accuracy. A partial chain cannot improve parity accuracy above 0.5 because at least one independent fair latent bit remains unobserved.

B1 is one-step expected-value-of-computation with stop available. The tuned depth-2 expectimax can use at most two query actions. The pre-run margin is 0.02 normalized terminal reward. The evaluation used 256 fresh latent-quality root clusters with no tuning on the evaluation roots.

## Results

| Comparator | Mean normalized improvement | Paired 95% root-bootstrap CI | One-sided sign-flip p | Result |
|---|---:|---:|---:|---|
| B1 | +0.23645 | [0.20645, 0.26645] | 0.00010 | Pass |
| Depth-2 expectimax | +0.23645 | [0.20645, 0.26645] | 0.00010 | Pass |

Both point estimates exceed 0.02 and both lower confidence bounds exceed zero. The exact full-horizon prior value is 0.7402; B1 and depth-2 value are 0.5.

## Interpretation and boundary

The new environment demonstrates a multi-step computation-necessity gap under explicitly complementary information. It resolves the structural defect diagnosed in the old Arena-Deep testbed, where depth-1 expectimax already achieved exact value. It does not show that deep search beats shallow search on arbitrary tasks. This is a synthetic stress-test result, not an external-validity claim.
