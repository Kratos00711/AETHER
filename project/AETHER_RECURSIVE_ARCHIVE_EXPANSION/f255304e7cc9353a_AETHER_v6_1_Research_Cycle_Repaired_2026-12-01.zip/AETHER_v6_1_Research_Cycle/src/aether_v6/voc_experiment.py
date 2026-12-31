from __future__ import annotations

import numpy as np

from .voc import GaussianBanditTree, run_uct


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

        for method in ("static", "dynamic", "uct", "random"):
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
            elif method == "uct":
                # UCT's action-selection rule is unchanged; observations are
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

            selected = int(np.argmax(tree.static_root_values()))
            regret = float(np.max(root_true) - root_true[selected])
            rows.append({
                "seed": seed,
                "method": method,
                "simple_regret": regret,
                "selected_root": selected,
                "leaf_visits": tree.n.tolist(),
                "latent_leaf_values": truth.tolist(),
                "prior_means": [PRIOR_MEAN] * 8,
                "prior_variances": [PRIOR_VARIANCE] * 8,
                "observation_variance": OBSERVATION_VARIANCE,
                "budget": int(budget),
                "mc_samples": int(samples),
            })
    return rows
