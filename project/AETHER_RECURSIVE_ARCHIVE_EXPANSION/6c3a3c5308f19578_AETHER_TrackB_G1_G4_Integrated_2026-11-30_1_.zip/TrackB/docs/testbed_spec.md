# Arena-Deep testbed specification — working design v1

**Status:** design and prototype; not yet accepted by G1. This document distinguishes implemented behavior from intended extensions.

## Purpose
Create a finite-horizon Bayesian decision problem in which computation can improve action selection because posterior-mean one-step greedy ignores the value of information and delayed consequences. The G1 gate tests whether a simulation-based planner beats B1 and a tuned depth-limited expectimax baseline on predeclared development cells.

## Current implemented core
`src/triage_b/arena_deep.py` implements a Bayesian contextual categorical response game:
- An agent selects one of K contexts/actions.
- Each context has an unknown categorical response distribution with a Dirichlet prior.
- The response is observed and updates only that context's posterior counts.
- Reward is the context/response payoff multiplied by the agent stake.
- Agent specification includes horizon, prior concentration vector, payoff matrix, and stake.
- Environment latent parameter `theta_star` and environment RNG are private to the simulator.
- Exact Bayes-adaptive DP is available for small finite instances.
- B1 selects the action with the largest exact posterior-mean immediate reward.
- A posterior-sampled trajectory estimator samples a private latent model and simulates complete remaining-horizon trajectories, updating simulated counts and replanning with B1 continuation.

## Important limitation of current core
The current response-game implementation does not yet include a distinct persistent world state, explicit information-gathering action with delayed payoff, learning-rate parameter, asynchronous agent readiness, deadlines, or a full contingent posterior-sampled tree-search planner. The full-trajectory estimator uses a fixed B1 continuation policy class. It must not be called BAMCP or described as a fully optimized posterior-sampling planner. The present code is a prototype, not the complete G1 testbed.

## Intended Arena-Deep v2 extension
- State: `(context_state, remaining_horizon, posterior_counts, public_history)`.
- Action families: exploit actions with immediate payoff; probe actions that incur a declared cost but reveal an observation about a context; delayed investment actions that alter future reward multipliers/state.
- Unknown parameters: independent or hierarchically coupled Dirichlet categorical response rows; all priors and concentration parameters in config.
- Information: only real observations update the real posterior. Simulated observations remain private to the planner.
- Delayed payoff: an investment action changes future state/reward, making a multi-step lookahead necessary.
- Heterogeneity: per-agent stake, prior concentration, horizon, response learning-rate (if non-conjugate adaptation is added, its update rule must be specified), and context count.
- Allocation extension: agents have readiness times and deadlines; the allocator chooses computation shares subject to a total budget and minimum-share floor. The single-agent necessity gate must pass before allocator hypotheses are tested.

## Exact oracle
The exact DP is authoritative only for the exact state/action/observation/reward semantics implemented in the same testbed. Reuse of T1ExactDP is a calibration comparison, not an oracle for Arena-Deep unless a state/action/reward isomorphism is proved. Exact DP horizon feasibility is measured empirically.

## G1 comparison design
- B1: exact posterior-mean immediate reward greedy at every real decision.
- Expectimax: depth-d posterior-predictive expectimax with a declared terminal evaluator; depth and evaluator tuned only on development roots.
- Simulation planner: must use a clearly stated contingent policy class and full-trajectory posterior sampling; planner-private randomness independent of the actual latent environment.
- Independent evaluation: all returned policies evaluated on held-out environment randomness, not trajectories used for selection.
- Primary metric: normalized decision regret `(V_BA - V_policy)/(payoff_range * horizon)` on exact instances.
- No G1 results exist as of this version.

## Design status
G1 is not run. Before G1: complete v2 stateful testbed, implement genuine posterior-sampled planning or state the restricted class precisely, implement expectimax, generate development roots from fresh entropy, freeze tuning budget, run non-leakage/determinism/correctness tests, then execute the prewritten G1 gate.
