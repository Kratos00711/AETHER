# AETHER v7.64–v7.65 — BAMCP Double-loop domain and prior validation

**Active line:** `current/v6.2`  
**Classification:** development-only; no confirmatory execution, tuning campaign, or gate promotion.

## v7.64 — source-grounded domain implementation

Added `src/aether_v6/bamcp_double_loop_v764.py`.

The true deterministic transition graph is transcribed from Guez, Silver & Dayan (2013), Figure 9(a), p. 867, and cross-checked against Strens (1999), Figure 4.3 and the accompanying description:

- Nine states, numbered 0–8; start state 0; actions `a` and `b`.
- Right loop: `0 --a--> 1 --> 2 --> 3 --> 4 --(a/b, reward 1)--> 0`; states 1–4 advance under either action.
- Left loop: `0 --b--> 5 --b--> 6 --b--> 7 --b--> 8 --(a/b, reward 2)--> 0`; at states 5, 6 and 7, action `a` returns to state 0 with zero reward.
- The deterministic true environment therefore yields reward 1 per five-step right-loop traversal and reward 2 per five-step left-loop traversal.
- Source experiment settings recorded: discount 0.95 and 1,000 environment steps.
- Independent symmetric Dirichlet-Multinomial transition prior for each state-action row, with each of nine components equal to `1/9` (total concentration 1).

The implementation provides true environment transitions, an explicit known state-action reward function, count validation, collapsed posterior predictive probabilities, and a lazy root-sampled Dirichlet model whose state-action transition row is drawn once and cached for one simulation.

**Reward-function boundary:** the source defines reward as R(s,a); Figure 9(a) labels both actions at state 4 with reward 1 and both actions at state 8 with reward 2. The implementation therefore treats these as known state-action rewards, independent of the successor sampled from the uncertain transition model. Author-code confirmation is still required before asserting complete implementation parity.

## v7.65 — independent prior sampler validation

Added `experiments/validate_bamcp_double_loop_v765.py` and `results/dev/bamcp_double_loop_prior_validation_v765.json`.

The development diagnostic checks the lazy sampler against independent analytic Dirichlet moments for alpha_i=1/9 and alpha_0=1:

- component mean: 1/9;
- component variance: alpha_i(alpha_0-alpha_i)/(alpha_0^2(alpha_0+1));
- row normalization and one-row-per-first-visit cache behavior.

The runner uses a fixed development seed and a predeclared Monte Carlo tolerance. This is a sampler validation, not a BAMCP return experiment or paper reproduction.

## Explicit non-claims and remaining gaps

- No full BAMCP search loop has yet been integrated with this domain.
- The source's rollout-learning details require faithful implementation; the paper describes off-policy Q-learning and an epsilon-greedy rollout with epsilon=0.5, but does not provide all practical learning-rate details in the inspected Appendix B.
- The 0.25 seconds/real environment step planning cap and 10–10,000 simulation sweep have not been reproduced.
- The 1,000-step online experiment and reported BAMCP mean return 387.6 ± 1.5 have not been reproduced.
- No SBOSS, BEB or BFS3 parity panel is included here.
- Grid5, Grid10 and Dearden's Maze remain unimplemented.
- G0–G6 statuses are unchanged; no confirmatory seed manifest or confirmatory run was created.

## Validation

- Targeted domain/prior tests: recorded in the v7.65 test run.
- Monte Carlo prior diagnostic: recorded in `results/dev/bamcp_double_loop_prior_validation_v765.json`.
- Full suite is not claimed unless separately run to completion.
