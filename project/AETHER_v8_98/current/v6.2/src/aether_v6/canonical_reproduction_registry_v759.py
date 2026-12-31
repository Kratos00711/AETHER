"""Source-grounded canonical comparator reproduction registry (v7.59).

The registry separates source-reported facts, AETHER operationalizations, and
unresolved reproduction requirements. It is a planning/audit artifact; it
never authorizes confirmatory execution or upgrades G4.
"""
from __future__ import annotations

REGISTRY = {
    "schema": "aether.canonical-reproduction-registry.v1",
    "classification": "DEVELOPMENT_REPRODUCTION_PLAN_NOT_CONFIRMATORY",
    "comparators": [
        {
            "id": "BMPS",
            "source": "Callaway et al. (2018), Learning to Select Computations, Sec. 4.2",
            "source_url": "https://auai.org/uai2018/proceedings/papers/269.pdf",
            "source_reported": {
                "arms": [2, 3, 4, 5], "total_metalevel_actions": 25,
                "computation_cost_range": [1e-4, 1e-1],
                "training": {"bo_iterations": 10, "episodes_per_iteration": 1000},
                "shortlist": {"best_weight_vectors": 5, "additional_evaluation_episode_count": 5000,
                              "per_candidate_vs_pooled_allocation": "not_explicitly_disambiguated_in_prose"},
                "test_episodes_per_cost_and_arm_condition": 2000,
                "comparators": ["optimal_metalevel_policy", "meta_greedy", "blinkered",
                                "full_deliberation", "DQN"],
                "DQN_training_steps": 5_000_000,
            },
            "aether_current": {
                "model_reference": "exact restricted Beta-Bernoulli metalevel model checked at small instances",
                "learned_policy": "BMPS feature-weight policy implemented; GP-BO settings are declared AETHER variant",
                "paper_grid_execution": "not completed",
            },
            "blocking": [
                "source does not enumerate exact discrete cost vector in inspected paper text",
                "shortlist 5000 episode allocation remains ambiguous; preserve both interpretations",
                "author BO implementation settings and source code parity not established",
                "DQN paper architecture/training details not fully source-equivalent",
                "full k=2..5 and h=25 execution plus disjoint train/selection/test evidence absent",
                "measured equal native-work and end-to-end wall-clock parity absent",
            ],
            "eligibility": "DEVELOPMENT_ONLY",
        },
        {
            "id": "IDS_VIDS",
            "source": "Russo & Van Roy (2017/2018), Learning to Optimize via Information-Directed Sampling",
            "source_url": "https://doi.org/10.1287/opre.2017.1663",
            "source_reported": {
                "model_families": ["Bernoulli bandits", "Gaussian bandits", "linear bandits"],
                "ids_objective": "squared expected one-period regret divided by mutual information about the optimal action",
                "vids_objective": "variance-based information proxy Var(E[R_a | A*])",
            },
            "aether_current": {
                "model": "independent Beta-Bernoulli arms",
                "posterior_statistics": "adaptive quadrature and high-precision finite-domain references",
                "policy_level": "development episode runner exists; source benchmark reproduction incomplete",
            },
            "blocking": [
                "select and reproduce source-aligned Bernoulli task conditions and policy-level outcomes",
                "quantify online Monte Carlo decision error and sensitivity to posterior draw count",
                "add matched tuning, information, native-work and end-to-end runtime panels",
                "keep IDS mutual information and V-IDS variance information separate",
            ],
            "eligibility": "DEVELOPMENT_ONLY",
        },
        {
            "id": "KG",
            "source": "Frazier, Powell & Dayanik (2008), A Knowledge-Gradient Policy for Sequential Information Collection",
            "source_url": "https://doi.org/10.1137/070693424",
            "source_reported": {
                "model": "independent Normal arm means with common known Normal observation-noise variance",
                "decision": "fixed measurement budget followed by terminal selection of the highest posterior-mean alternative",
                "special_cases": ["one measurement remaining", "two alternatives"],
            },
            "aether_current": {
                "beta_bernoulli": "exact one-step specialization retained as a distinct model",
                "independent_normal": "v7.60 policy and fixed-budget development harness added",
                "correlated_normal": "formula reference exists; full correlated-belief policy runner not yet integrated",
            },
            "blocking": [
                "source-aligned fixed-budget policy study is a bounded development diagnostic, not the full 100-problem / 1e5-replication paper study",
                "reproduce broader source parameter/problem distribution and competitor set",
                "integrate exact Gaussian KG as a role-specific panel, not as a replacement for Beta-Bernoulli KG",
                "matched compute and wall-clock accounting absent",
            ],
            "eligibility": "DEVELOPMENT_ONLY",
        },
        {
            "id": "VOC_STATIC_DYNAMIC",
            "source": "Sezener & Dayan (2020), Static and Dynamic Values of Computation in MCTS",
            "source_url": "https://proceedings.mlr.press/v124/sezener20a.html",
            "source_reported": {
                "environments": ["bandit-trees", "4x4 peg solitaire with 9 randomly placed pegs"],
                "bandit_tree": {"depth": 7, "arms": 128, "requested_transition_probability": 0.75,
                                "budgets": {"correlated": 128, "uncorrelated": 500},
                                "reward_world_seeds": {"correlated": 10000, "uncorrelated": 5000}},
                "methods": ["UCT", "VOI-based", "Thompson", "Bayes UCT", "VOC(phi_n)"],
                "pst_heights": {"VOI_based": 1, "VOC_and_Bayes_UCT_bandit_tree": 4,
                                "VOC_and_Bayes_UCT_peg_solitaire": 2},
                "dynamic_voc_on_stochastic_bandit_tree": "not implemented in paper due computational expense; VOC(phi_n) used",
                "tuning": "same number of hyperparameter evaluations across methods",
            },
            "aether_current": {
                "environment": "binary bandit-tree operationalization and stochastic PST exist",
                "posterior": "Gaussian posterior and Definition-3 VOC(phi) exist",
                "rollout": "persistent UCT leaf rollout sampler exists; adaptive/nonstationary likelihood bias remains documented",
            },
            "blocking": [
                "full depth-7/128-arm paper benchmark not yet reproduced",
                "paper appendix covariance-coordinate and noise details require source-level extraction or author-code confirmation",
                "Bayes UCT and VOI-based canonical policies not implemented as complete benchmark methods",
                "paper hyperparameter grid and equal evaluation counts not reproduced",
                "rollout likelihood calibration and bias/convergence envelope incomplete",
                "VOC(psi_n) is not required for the stochastic bandit-tree panel in the paper; do not add it as a claimed paper comparator there",
            ],
            "eligibility": "DEVELOPMENT_ONLY",
        },
        {
            "id": "BAMCP",
            "source": "Guez, Silver & Dayan (2013), Scalable and Efficient Bayes-Adaptive Reinforcement Learning Based on MCTS",
            "source_url": "https://www.jair.org/index.php/jair/article/view/10861",
            "source_reported": {
                "discount": 0.95,
                "domains": {
                    "Double_loop": {"states": 9, "actions": 2, "environment_steps": 1000},
                    "Grid5": {"grid": "5x5", "reset_and_reward_opposite_corners": True,
                              "transition_failure_probability": 0.2, "environment_steps": 1000},
                    "Grid10": {"grid": "10x10", "reset_and_reward_opposite_corners": True,
                               "transition_failure_probability": 0.2, "environment_steps": 2000},
                    "Dearden_maze": {"states": 264, "flags": 3, "environment_steps": 20000,
                                    "special_state_reward": "number of flags collected since last visit"},
                },
                "BAMCP": {"root_sampling": True, "lazy_sampling": True, "rollout_learning": True,
                          "uct_exploration_constant": 3, "rollout_epsilon_greedy_epsilon": 0.5,
                          "simulation_range": [10, 10000]},
                "discount": 0.95,
                "priors": {"Double_loop": "symmetric Dirichlet alpha=1/|S|",
                           "grids_and_maze": "sparse Dirichlet-Multinomial"},
                "planning_time_caps_seconds_per_step": {"Double_loop": 0.25, "Grid5": 1.0,
                                                          "Grid10": 1.0, "Dearden_maze": 1.5},
                "evaluation_metric": "total undiscounted reward over the stated environment-step horizon",
                "reported_best_mean_return_and_ci": {"Double_loop": [387.6, 1.5], "Grid5": [72.9, 3.0],
                                                       "Grid10": [32.7, 3.0], "Dearden_maze": [965.2, 73.0]},
            },
            "aether_current": {
                "arena_algorithm": "root-sampled UCT core in Beta-Bernoulli Arena",
                "arena_reference": "independent exact Bayes-adaptive recursion on tiny Arena cases",
                "double_loop_domain": "v7.64 source-grounded deterministic 9-state / 2-action domain; gamma=.95; 1000-step horizon",
                "double_loop_prior": "independent Dirichlet rows, alpha=1/9 per successor; v7.65 analytic-moment sampler validation",
                "double_loop_planner": "v7.66 Python root-sampled lazy UCT with Q-learning rollout; c=3 and epsilon=.5; AETHER rollout alpha=.1 is not a source-specified setting",
                "double_loop_development_run": "v7.67 single 1000-step integration smoke at 10 simulations/decision and depth cap 32; not paper performance reproduction",
                "paper_domains": "Double-loop domain and prior implemented; Grid5, Grid10 and Dearden Maze not implemented",
            },
            "blocking": [
                "verify the reward and rollout-learning details against the authors' C++ implementation",
                "reproduce the 0.25-second-per-step Double-loop planning-time sweep across 10 to 10000 simulations",
                "reproduce multiple-run Double-loop mean return and confidence interval; one integration trajectory is not a performance estimate",
                "implement sparse Dirichlet-Multinomial prior and collapsed sampling semantics for grid/maze domains",
                "implement and validate Grid5, Grid10 and Dearden Maze before claiming full paper-domain coverage",
                "reproduce applicable SBOSS, BEB and BFS3 comparison panels with source parameter grids and timing parity",
                "do not conflate AETHER Beta-Bernoulli Arena exact-oracle tests or low-compute Double-loop smoke with paper benchmark reproduction",
            ],
            "eligibility": "DEVELOPMENT_ONLY",
        },
    ],
    "global_rules": [
        "Role-specific benchmark panels only; no universal leaderboard across unlike action spaces.",
        "Source facts, AETHER operationalizations and unresolved implementation choices must remain separately labelled.",
        "A toy mathematical reference does not imply paper empirical reproduction or canonical implementation parity.",
        "No confirmatory execution until G0-G5 pass and G6 freezes the protocol and disjoint seed manifests.",
        "This registry cannot promote G4 or any other scientific gate.",
    ],
}


def validate_registry(registry=REGISTRY):
    if registry.get("schema") != "aether.canonical-reproduction-registry.v1":
        raise ValueError("unsupported canonical reproduction registry")
    ids = [item.get("id") for item in registry.get("comparators", [])]
    expected = {"BMPS", "IDS_VIDS", "KG", "VOC_STATIC_DYNAMIC", "BAMCP"}
    if set(ids) != expected or len(ids) != len(expected):
        raise ValueError("registry must contain the five declared comparator families")
    for item in registry["comparators"]:
        for field in ("source", "source_url", "source_reported", "aether_current", "blocking", "eligibility"):
            if field not in item:
                raise ValueError(f"{item['id']} missing {field}")
        if item["eligibility"] != "DEVELOPMENT_ONLY":
            raise ValueError("registry must not promote confirmatory eligibility")
    return True
