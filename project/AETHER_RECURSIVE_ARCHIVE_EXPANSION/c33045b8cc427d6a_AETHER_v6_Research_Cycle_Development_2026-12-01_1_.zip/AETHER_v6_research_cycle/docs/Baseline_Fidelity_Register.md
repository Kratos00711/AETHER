# AETHER v6 — Baseline fidelity register

**Rule:** a baseline is either implemented from its published algorithm and passes its own correctness checks, or it is marked excluded. A heuristic with a familiar name is not a faithful baseline.

| Baseline | Canonical target | Correct task / role | v6 implementation and evidence | Remaining acceptance gate |
|---|---|---|---|---|
| BMPS | Callaway et al., *Learning to Select Computations* | Metalevel policy over computation actions | One-parameter prediction and multi-option Beta-Bernoulli metalevel tasks; VOI1, VPI, VPI-sub, cost; constrained weights; GP Bayesian optimization; exact metalevel DP, meta-greedy and blinkered references; unit tests | Tuning parity, canonical k=2..5 evaluation, sufficient BO budget, holdout parity, overhead audit |
| Static VOC | Sezener & Dayan, 2020 | MCTS computation selection using static value function | Static \(\phi_n\) values and one-step VOC-greedy for independent Gaussian deterministic bandit-tree | Validate against paper toy calculations, quantify posterior/VOC MC error, match computation budget |
| Dynamic VOC | Sezener & Dayan, 2020 | MCTS computation selection accounting for future computations/actions | Dynamic \(\psi_n\) values and one-step VOC-greedy using nested Monte Carlo for independent Gaussian deterministic bandit-tree | Validate expected-max estimates, quantify nested-MC error, add paper-style reference test |
| IDS | Russo & Van Roy | Object-level online action selection | Squared expected instantaneous regret / posterior mutual information about optimal action; two-point action-mixture search; independent Beta-Bernoulli arms; unit tests | Posterior-sample convergence and canonical benchmark replication; correlated-arm extension |
| V-IDS | Russo & Van Roy variance-based variant | Object-level online action selection | Published variance-based information ratio using \(v(a)=\mathrm{Var}(\mathbb E[R_a\mid A^*])\); independent Beta-Bernoulli arms; unit tests | Posterior-sample convergence and canonical benchmark replication |
| KG | Canonical knowledge gradient | One-step information acquisition / ranking | Exact one-step KG for independent Beta-Bernoulli arms; exact predictive outcome integration; unit tests | Canonical numerical cross-check and matched benchmark integration |
| BAMCP | Guez, Silver & Dayan | Bayes-adaptive sequential planning | Independent root-sampled UCT implementation; one posterior model per simulation held fixed through the trajectory; belief/history state tree; B1 rollout; no true-parameter API; horizon-3 exact-DP agreement at 5,000 simulations | Broader exact-DP calibration ladder, source-level audit, hyperparameter/tuning parity, matched budgets |
| Exact Bayes-adaptive DP | Dynamic programming oracle | Small-instance calibration only | Finite-horizon stateful Beta-Bernoulli DP with memoization | Independent brute-force enumeration and state-count scaling audit |
| AETHER THINK | Proposed method | Metareasoning stopping | Component-specific marginal R_comp reduction/cost interface; generic COMPUTE/PROBE/ACT router | Full estimator-to-planner integration and matched comparison against BMPS/VOC |
| AETHER allocator | Proposed method | Shared computation allocation | Greedy absolute marginal R_comp reduction per cost; minimum-share floor and deadlines; CRR excluded | Multi-agent integration, G3 headroom, fairness and wall-clock tests |

## Fairness and comparability

IDS/V-IDS/KG choose environment-level information-gathering actions; BMPS and VOC choose computations; BAMCP chooses object-level actions in a Bayes-adaptive planning tree. These are not interchangeable actions. Compare them in role-appropriate panels on a common underlying Bayesian problem; do not collapse them into a single leaderboard. If a method is not defined for a task, mark it N/A rather than inventing an adaptation and calling it canonical.

## Tuning parity

Each method receives the same development roots, number of hyperparameter/configuration evaluations, compute allowance, and objective within its task. Report method-specific required parameters, tuning trials, selected values, and runtime. Freeze all choices before confirmatory seed generation.
