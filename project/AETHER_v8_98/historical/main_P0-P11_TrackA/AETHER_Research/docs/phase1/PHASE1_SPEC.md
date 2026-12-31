# AETHER Phase 1 — approved T1 specification

**Approval:** user approved the proposed specification on 27 November 2026.

## Environment

- Three agent actions `A0..A2` and three opponent actions `B0..B2`.
- Agent-perspective cyclic payoff matrix `[[0,-1,+1],[+1,0,-1],[-1,+1,0]]`.
- The agent's selected action `a` selects opponent response context `a`.
- Each context row has an independent `Dirichlet(1,1,1)` prior. The opponent response is categorical from the selected row; only that row is updated.
- The opponent model is fixed during an episode. The agent observes each response.
- Latent opponent types are deferred.
- Development horizons are 4 and 6; horizon 8 is an extension/tractability measurement.

## Exact objective

The oracle maximizes expected cumulative reward over the finite horizon, adapting future actions to observed opponent responses. The state is the nine integer response counts `n[a,b]`. For remaining horizon `h>0`:

`V(n,h) = max_a sum_b p(b|n,a) * (r(a,b) + V(n+e[a,b], h-1))`

where `p(b|n,a) = (alpha_b+n[a,b]) / (sum_j alpha_j + sum_j n[a,j])` and `V(n,0)=0`.

The recurrence is exact because the independent Dirichlet-categorical model is conjugate. It integrates the posterior analytically; it does not sample opponent parameters.

## Independent validation

Three cross-checks are provided:

1. Memoized top-down Bellman recursion (the production exact oracle).
2. Bottom-up enumeration of every nine-dimensional weak composition with total count from 0 through H, filling layers from H down to 0.
3. Exhaustive enumeration of every deterministic contingent action tree for horizons 0–2, evaluating each complete policy by direct outcome-probability summation rather than Bellman maximization.

The bottom-up and top-down solvers use different evaluation orders and storage strategies. The exhaustive policy enumerator is a structurally independent tiny-instance check. Tests compare root values and tie-broken root actions, and check the count-state total against `binomial(H+9,9)`.

## Semantics and limitations

- This is a Bayesian adaptive repeated-game oracle, not a fixed-policy root-action oracle.
- Its optimal value is expected total reward under the specified prior and model.
- The cyclic game is symmetric; the initial root action values tie. The deterministic tie-break chooses action 0. This does not mean action 0 is strategically superior.
- The oracle assumes the contextual rows are stationary throughout an episode and conditionally independent a priori.
- The phase does not implement THINK, PROBE, ACT, CRR, rollout estimators, multi-agent allocation, or Arena-N.
