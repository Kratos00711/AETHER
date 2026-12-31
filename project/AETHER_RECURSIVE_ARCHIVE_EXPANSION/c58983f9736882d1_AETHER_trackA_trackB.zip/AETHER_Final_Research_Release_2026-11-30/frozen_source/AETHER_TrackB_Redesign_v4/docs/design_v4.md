# AETHER Track B — Computational Environment Redesign v4

**Status:** new development track; all v1–v3 Track B outcomes remain historical and unchanged.

## Research question

Can explicit multi-step value-of-computation planning and posterior-conditioned shared-budget allocation outperform myopic computation and equal-share allocation when information has complementary value and compute is scarce?

## Environment: complementary diagnostic chain

Each project has a hidden quality regime `Z ∈ {high, low}` with prior `P(high)=0.5`, and a latent fair binary diagnostic vector of length `d=2`. The terminal decision predicts the XOR/parity of the two latent bits. A project exposes one screening computation and two diagnostic computations:

- Screen: `P(+|high)=0.95`, `P(+|low)=0.05`.
- Each diagnostic is a binary symmetric channel with accuracy `q_high=0.99` or `q_low=0.51`, depending on `Z`.
- The terminal parity decision is scored 1 if correct, 0 otherwise.
- Until both diagnostic bits are measured, at least one fair unobserved bit makes the best terminal parity accuracy exactly 0.5. Once both are observed, expected accuracy is `0.5 + 0.5*(2q_Z-1)^2`.

This gives the first computation a non-myopic role: the screen is useful because it predicts the value of the two subsequent computations; it does not itself improve the parity decision. A depth-1 or depth-2 planner cannot reach the terminal decision, while a depth-3 planner can. The construction is an explicit stress test of complementary information, not a claim that real-world tasks generally have parity rewards.

## Multi-project environment

There are four independent projects with known stakes `(1.0, 1.1, 0.9, 1.2)`. Each project is screened once. A shared budget of 10 query units then allows six diagnostic units. A completed project requires both diagnostic units; incomplete projects retain chance-level terminal accuracy. Methods receive the same public prior, project stakes, observations, and total query budget; only the allocator differs.

- Equal split: distribute diagnostic units evenly after screening; deterministic remainder goes to lowest project IDs. Under the declared 10-unit budget this completes two projects.
- Dynamic allocator: compute each project's posterior expected marginal terminal-value gain per two-query completion and complete the three highest-value projects using the G4-selected score blend `w=0.5` between prior and screen-conditioned marginal value.
- Static prior allocator: rank only by prior expected gain and complete the three selected projects.
- Oracle allocator: rank by latent `Z`; diagnostic upper bound only, never a deployable competitor.

## Exact targets

For one project, posterior high probabilities are 0.95 after a positive screen and 0.05 after a negative screen. Expected full-plan accuracy is 0.7402. B1 and depth-2 stop at 0.5. Perfect information is 1.0. Therefore `EVPI=0.2598`, B1-relative `R_comp=0.2402`, and total regret is 0.5; the decomposition closes exactly.

For the stopping study, compute cost is 0.03 per query. After a positive screen, expected gain from the two diagnostics exceeds their cost; after a negative screen, it is below cost. The adaptive stopping policy therefore stops after a negative screen and completes after a positive screen.

## Scope and limitations

This v4 environment is a controlled synthetic metareasoning benchmark. It does not establish performance on Arena-N, lunar imagery, real opponents, real production scheduling, or an external dataset. The parity construction is intentionally adversarial to shallow lookahead. Follow-on validation on non-parity and externally grounded tasks is required before any broad applied claim.
