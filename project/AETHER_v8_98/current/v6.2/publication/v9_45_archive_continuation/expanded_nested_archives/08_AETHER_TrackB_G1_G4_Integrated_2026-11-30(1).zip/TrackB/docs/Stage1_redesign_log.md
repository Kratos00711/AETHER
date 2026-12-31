# Stage 1 development redesign log

## Redesign 1 — 2026-11-30 — common random numbers + higher simulation budget

**Trigger:** Initial held-out development G1 evaluation did not meet the predeclared margin. Posterior-sampled planner improvements were negative versus B1 (-0.02040) and tuned expectimax (-0.02517); both paired cluster intervals crossed zero. These values are from `results/trackB/dev/g1_development_evaluation.json`.

**Change made before rerun:** (1) use common random-number seeds across candidate root actions within a planner decision to reduce Monte Carlo comparison noise; (2) increase the two planner tuning configurations from 32/64 to 128/256 trajectories per candidate action. Expectimax keeps the same two configurations (depth 1 and 2). Tuning and held-out root partitions remain unchanged. Gate margin δ_nec=0.02 and inference remain unchanged.

**Rationale:** The first run suggests simulation variance and/or continuation-policy quality may be limiting the planner. Common random numbers and a larger but still finite budget address variance without changing the estimand or gate threshold.

**Status:** redesign 1 declared before rerun; results pending.

## Redesign 2 — 2026-11-30 — increase trajectory budget

**Trigger:** Redesign 1 improved tuning-root macro reward but the held-out G1 improvements remained below zero versus B1 (-0.00781) and expectimax (-0.01259); both paired cluster intervals included zero.

**Change made before rerun:** retain the common-random-number comparison and increase the two posterior-sampled planner configurations to 512 and 1,024 full trajectories per candidate action. Expectimax retains depths 1 and 2. Tuning/evaluation partitions and gate margin remain fixed.

**Rationale:** Test whether the negative held-out point estimate is driven by Monte Carlo action-ranking noise. This is a development-only budget change within the declared redesign allowance, not a change to the gate threshold.

**Status:** redesign 2 declared before rerun; results pending.

**Execution note for redesign 2:** the first background attempt was interrupted by the execution environment before it wrote or exposed any outcomes. It was terminated without reading intermediate metrics. The development roots remain development-only and were reused. Before retrying, per-agent seed derivation was corrected to use a stable SHA-256-derived agent-specific stream; the same derived stream is paired across methods for that agent, while agents no longer share RNG streams. The retry is explicitly a pilot, not a formal G1 run, because the required persistent state/probe/delayed-payoff semantics remain absent.

## Stateful Arena-Deep v2 testbed design — 2026-11-30

The response-game pilot was not eligible for G1 because it lacked explicit persistent state, probe actions, and delayed rewards. A separate v2 testbed was implemented before a formal G1 attempt. It has Beta-Bernoulli unknown context success rates; `probe` pays a cost and returns an observation; `invest` pays a cost and sets a persistent investment bit; `harvest` returns a state-dependent success reward and an observation. Exact Bayes-adaptive DP, B1, depth-d expectimax, and a posterior-sampled full-trajectory planner with private sampled-model DP continuations are implemented in `src/triage_b/arena_deep_stateful.py` and `src/triage_b/posterior_sampling_stateful.py`. Gate design v2 was written to `gate_spec.md` before the v2 run.

The first v2 runner launch was stopped before any outcomes were written or inspected because the gate-spec v2 block had not yet been committed. It consumed no confirmatory seeds and did not count as a G1 run. The same development roots remain valid for the corrected rerun.

**Chunking correction:** a second v2 launch was terminated before results were inspected because it did not yet checkpoint each agent/root/config result. The corrected runner `scripts/run_g1_stateful_chunked.py` writes an atomic JSON checkpoint after every completed task and resumes by skipping completed keys. It uses the same development-only root partition and unchanged gate spec.

## Redesign 3 — 2026-11-30 — coherent posterior update, tuning parity, and inner replication

**Trigger:** Audit of the corrected v3 runner and its saved output identified two methodological issues and one precision limitation. First, expectimax candidate configurations were selected using raw reward while posterior-sampled configurations were selected using normalized return; this violated tuning-metric parity. Second, two agent variants used fractional Beta pseudo-count updates (learning rates 0.8 and 0.6) while the simulator generated ordinary Beta-Bernoulli observations and the reference was described as exact Bayes-adaptive. Fractional updates are generalized/power-likelihood updates, not the ordinary conjugate posterior for that generative model. Third, the held-out conditional policy values used eight outcome replications per root-agent-method, leaving appreciable inner Monte Carlo uncertainty.

**Changes frozen before v4 development rerun:** (1) set all three learning rates to 1.0, making posterior updates coherent with the stated Beta-Bernoulli generative model; (2) rank all expectimax and posterior-sampled tuning configurations using the same normalized-return metric on the same development roots, agents, and replications; (3) use M in {32,64} for posterior-sampled tuning and depth in {1,2} for expectimax; (4) increase held-out conditional outcome replications from 8 to 16; (5) retain the 0.02 G1 practical margin and the paired root-cluster inference rule. A checkpointed runner is used.

**Integrity classification:** development-only. The development root family has already been used in prior Track B pilots and cannot become confirmatory by re-use. No confirmatory seeds are consumed.

**Execution feasibility amendment (before outcomes):** The first v4 process was stopped during tuning after partial task completion because M=64 per root action made task runtime impractical in the available execution window. No policy-performance summaries were produced or inspected; the partial checkpoint is retained for audit and is not used by the revised run. The executable v4 configuration returns to M candidates {16,32} and eight held-out outcome replications, retaining the two substantive corrections (learning_rate=1 and normalized tuning parity). This is a resource-feasibility adjustment made before outcome inspection, not a response to performance results.

### G1 root-sampled posterior MCTS diagnostic — v1 (development only)
Date: 2026-11-30. This is a new planner-family diagnostic, not a confirmatory gate run.

**Motivation:** The v5 planner samples a latent model for each trajectory and uses an exact known-theta finite-horizon continuation action at each simulated replan. This is a posterior-sampled/Thompson-style rollout policy, not a shared-tree Bayesian search method. Increasing its trajectory count cannot make it equivalent to a tree-search planner. A distinct root-sampled posterior MCTS candidate was therefore implemented rather than relabelling the old method.

**Algorithm:** `root_sampled_mcts_action` samples one latent theta from the current Beta posterior per simulation and holds it fixed along that simulated trajectory. Tree nodes are keyed only by observable posterior counts, investment mask, and remaining horizon. UCB selects actions; unexpanded continuations use posterior-mean B1 rollout. The planner API receives no true-theta argument. The exact DP remains an external diagnostic oracle only.

**Tuning:** M in {64,128,256}, UCB exploration constant c=1.4, two outcome replications per tuning root-agent-configuration, normalized expected return, first 32 existing development roots. Selected M=256, c=1.4. Candidate scores: 0.30098, 0.32447, 0.34202 respectively.

**Held-out development evaluation:** last 32 existing development roots, eight outcome replications per root-agent-method. Root-cluster bootstrap and sign-flip inference as in the prior G1 development design. Versus B1, improvement=0.30292, 95% CI [0.27425,0.32900], p=0.00010. Versus depth-1 expectimax, improvement=-0.01868, 95% CI [-0.03420,-0.00335], p=0.9871. G1 remains failed. The MCTS is substantially better than B1 but worse than expectimax on this evaluation.

**Interpretation and next tuning direction:** This rules out the claim that the first modest-budget UCB-MCTS configuration solves the G1 necessity gap. It does not establish that root-sampled MCTS is intrinsically inferior: M=256 may be inadequate for this branching/horizon regime, and the current UCB rollout has no informed prior. Next candidate is a carefully specified PUCT / progressive-bias variant using depth-1 expectimax action values as priors, followed by a higher-budget sensitivity curve. Keep the same environment, reward scale, root partition, and gate margin. Do not tune environment parameters to manufacture a pass.

**Artifacts:** `src/triage_b/posterior_sampling_stateful.py`, `run_g1_mcts_v1.py`, `results/trackB/dev/g1_root_sampled_mcts_v1.json`, `results/trackB/dev/g1_root_sampled_mcts_v1_checkpoint.json`, `results/trackB/dev/g1_mcts_root_diagnostic.json`.
