from __future__ import annotations

import numpy as np

from .voc import GaussianBanditTree, run_hierarchical_ucb
from .voc_reference import expected_max_independent_normals


PRIOR_MEAN = 0.0
PRIOR_VARIANCE = 0.15 ** 2
OBSERVATION_VARIANCE = 0.2


def _problem(seed: int):
    """Create a Bayesian problem without revealing the latent leaf values.

    The planner receives the same known Gaussian prior for every leaf. The
    environment independently samples one persistent latent value per leaf.
    Computation observations are generated around those fixed latent values.
    """
    truth_rng = np.random.default_rng(int(seed) ^ 0xA17E2)
    truth = truth_rng.normal(PRIOR_MEAN, np.sqrt(PRIOR_VARIANCE), size=8)

    groups = [[0, 1, 2, 3], [4, 5, 6, 7]]
    prior_means = np.full(8, PRIOR_MEAN, dtype=float)
    prior_variances = np.full(8, PRIOR_VARIANCE, dtype=float)
    tree = GaussianBanditTree(
        groups, prior_means, prior_variances, OBSERVATION_VARIANCE
    )
    return tree, truth




def bayes_terminal_root_values(tree: GaussianBanditTree) -> np.ndarray:
    """Posterior expected-max value for each root group.

    This is the common terminal decision rule for cross-method evaluation;
    it is distinct from Static VOC's max-posterior-mean approximation.
    """
    return np.asarray([
        expected_max_independent_normals(tree.mu[list(group)], tree.var[list(group)])
        for group in tree.groups
    ], dtype=float)


def run_voc_pilot(seeds, budget=16, samples=2500):
    """Run a development-only static/dynamic VOC comparison.

    All methods share the same latent problem for a given root seed. They do
    not receive the latent values. Observations are generated from the fixed
    latent leaf value plus independent Gaussian measurement noise.
    """
    rows = []
    for seed in seeds:
        seed = int(seed)
        _, truth = _problem(seed)
        root_true = np.asarray(
            [max(truth[list(group)]) for group in ([0, 1, 2, 3], [4, 5, 6, 7])]
        )

        for method in ("static", "dynamic", "hierarchical_ucb", "random"):
            tree, method_truth = _problem(seed)
            # Guard against accidental changes that break paired evaluation.
            if not np.array_equal(truth, method_truth):
                raise RuntimeError("paired methods did not receive the same latent world")

            observation_rng = np.random.default_rng(seed ^ 0x0B5E7)
            if method in ("static", "dynamic"):
                for t in range(budget):
                    leaf, scores = tree.choose_computation(
                        method, samples=samples, seed=(seed ^ 0x1234) + t * 104729
                    )
                    y = float(observation_rng.normal(
                        truth[leaf], np.sqrt(tree.noise)
                    ))
                    tree.observe(leaf, y)
            elif method == "hierarchical_ucb":
                # This is a custom hierarchical-UCB heuristic, not canonical UCT; observations are
                # drawn from the same latent-world model as the VOC methods.
                group_n = np.zeros(len(tree.groups), dtype=int)
                group_sum = np.zeros(len(tree.groups), dtype=float)
                leaf_n = np.zeros(len(tree.mu), dtype=int)
                for t in range(budget):
                    unvisited = np.flatnonzero(group_n == 0)
                    if len(unvisited):
                        g = int(unvisited[0])
                    else:
                        scores = (
                            group_sum / group_n
                            + 1.4 * np.sqrt(np.log(t + 1) / group_n)
                        )
                        g = int(np.argmax(scores))
                    leaves = list(tree.groups[g])
                    unvisited_leaves = [i for i in leaves if leaf_n[i] == 0]
                    if unvisited_leaves:
                        leaf = unvisited_leaves[0]
                    else:
                        leaf = int(max(
                            leaves,
                            key=lambda i: (
                                tree.mu[i]
                                + 1.4 * np.sqrt(
                                    np.log(group_n[g] + 1) / leaf_n[i]
                                )
                            ),
                        ))
                    y = float(observation_rng.normal(
                        truth[leaf], np.sqrt(tree.noise)
                    ))
                    tree.observe(leaf, y)
                    group_n[g] += 1
                    group_sum[g] += y
                    leaf_n[leaf] += 1
            else:
                random_rng = np.random.default_rng(seed ^ 0x9ABC)
                for _ in range(budget):
                    leaf = int(random_rng.integers(0, len(tree.mu)))
                    y = float(observation_rng.normal(
                        truth[leaf], np.sqrt(tree.noise)
                    ))
                    tree.observe(leaf, y)

            # Follow each algorithm's own terminal value definition, as in
            # Algorithm 1 of Sezener & Dayan: Static uses phi (max posterior
            # means), Dynamic uses psi (posterior expected maxima). UCT/random
            # use the common static plug-in terminal estimator. Also report a
            # common Bayes expected-max decision as a sensitivity diagnostic.
            bayes_terminal_values = bayes_terminal_root_values(tree)
            static_terminal_values = tree.static_root_values()
            if method == "dynamic":
                method_terminal_values = bayes_terminal_values
                terminal_rule = "dynamic_psi_posterior_expected_max"
            else:
                method_terminal_values = static_terminal_values
                terminal_rule = "static_phi_max_posterior_mean"
            selected = int(np.argmax(method_terminal_values))
            regret = float(np.max(root_true) - root_true[selected])
            common_selected = int(np.argmax(bayes_terminal_values))
            common_regret = float(np.max(root_true) - root_true[common_selected])
            static_selected = int(np.argmax(static_terminal_values))
            static_regret = float(np.max(root_true) - root_true[static_selected])
            rows.append({
                "seed": seed,
                "method": method,
                "simple_regret": regret,
                "selected_root": selected,
                "terminal_decision_rule": terminal_rule,
                "terminal_values": method_terminal_values.tolist(),
                "common_bayes_selected_root": common_selected,
                "common_bayes_simple_regret": common_regret,
                "common_bayes_terminal_values": bayes_terminal_values.tolist(),
                "static_plugin_selected_root": static_selected,
                "static_plugin_simple_regret": static_regret,
                "leaf_visits": tree.n.tolist(),
                "latent_leaf_values": truth.tolist(),
                "prior_means": [PRIOR_MEAN] * 8,
                "prior_variances": [PRIOR_VARIANCE] * 8,
                "observation_variance": OBSERVATION_VARIANCE,
                "budget": int(budget),
                "mc_samples": int(samples),
            })
    return rows
