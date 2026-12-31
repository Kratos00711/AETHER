"""BBRL v7.82 source-aligned analysis and SBOSS action projection.

Derived from Castronovo et al. (2016), Appendix A Algorithms 9-10 and
Appendix C. This is an independent Python implementation, not author C++
source parity. The paper's Appendix C calls the mean squared paired difference
its standard deviation; this module records that quantity as a variance and
uses its square root as sigma in the stated Z statistic.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Sequence

from .bayes_rl_reference_baselines_v774 import (
    SBOSSConfig,
    SBOSSReferenceAgent,
    _value_iteration,
)


def project_expanded_action_index(expanded_action_index: int, n_base_actions: int) -> int:
    """Apply BBRL Algorithm 10 literally: expanded action index modulo |U|."""
    if isinstance(expanded_action_index, bool) or not isinstance(expanded_action_index, int) or expanded_action_index < 0:
        raise ValueError("expanded action index must be a nonnegative integer")
    if isinstance(n_base_actions, bool) or not isinstance(n_base_actions, int) or n_base_actions < 1:
        raise ValueError("number of base actions must be a positive integer")
    return expanded_action_index % n_base_actions


class SBOSSExpandedActionReferenceAgentV782(SBOSSReferenceAgent):
    """v7.82 SBOSS port with literal expanded-action modulo projection.

    Samples are appended action-major, exactly in the order of the published
    nested loops (state-action pair, then sample). The merged MDP's action IDs
    are the indices in that concatenated list. The selected ID is projected
    with `% n_actions`; it is not replaced by the originating base-action
    label. The sample-count ceil/minimum-one and cap conventions remain
    explicit departures from the mathematical pseudocode.
    """
    algorithm_id = "SBOSS_CASTRO_PRE CUP_2010_PSEUDOCODE_PORT_V782".replace(" ", "")

    def _rebuild(self, mean, seed):
        p = self.posterior
        rng = random.Random(seed)
        merged_models = [[] for _ in range(p.n_states)]
        sample_counts = []
        sample_origins = []
        capped = False
        state_expanded_action_counts = []
        for s in range(p.n_states):
            expanded_id = 0  # each state has its own merged action set
            per_action = []
            for a in range(p.n_actions):
                variance = p.variance_row(s, a)
                requested = max(1, math.ceil(max(variance) / self.config.epsilon))
                k = min(requested, self.config.max_samples_per_row)
                capped |= k < requested
                per_action.append(k)
                for sample_index in range(k):
                    row = p.sample_row(s, a, rng)
                    merged_models[s].append((expanded_id, row, p.expected_reward(s, a, row)))
                    sample_origins.append({
                        "expanded_action_id": expanded_id,
                        "state": s,
                        "source_base_action": a,
                        "sample_index_for_source_action": sample_index,
                        "projected_base_action": project_expanded_action_index(expanded_id, p.n_actions),
                    })
                    expanded_id += 1
            sample_counts.append(per_action)
            state_expanded_action_counts.append(expanded_id)
        _values, expanded_policy, iterations = _value_iteration(
            merged_models,
            self.config.gamma,
            tolerance=self.config.tolerance,
        )
        projected_policy = tuple(
            project_expanded_action_index(action_id, p.n_actions)
            for action_id in expanded_policy
        )
        self._last_mean = mean
        self._policy = projected_policy
        self._last_diag = {
            "algorithm_id": self.algorithm_id,
            "samples_per_state_action": sample_counts,
            "sample_cap_hit": capped,
            "value_iteration_iterations": iterations,
            "action_projection": "expanded_action_id % n_base_actions",
            "expanded_policy": list(expanded_policy),
            "projected_policy": list(projected_policy),
            "expanded_action_origins": sample_origins,
            "expanded_action_count_per_state": state_expanded_action_counts,
            "sample_order": "state-major, base-action-major, sample-major",
            "rounding_convention": "ceil(max variance / epsilon), minimum one, then cap",
            "author_cpp_parity": False,
        }


@dataclass(frozen=True)
class PairedSampledZResult:
    n: int
    mean_difference: float
    population_variance_difference: float
    standard_deviation_difference: float
    z_statistic: float
    critical_value: float
    one_sided_p_value: float
    alpha: float
    significant_a_better: bool
    interpretation: str


def paired_sampled_z_test(
    scores_a: Sequence[float],
    scores_b: Sequence[float],
    *,
    alpha: float = 0.05,
    minimum_n: int = 30,
) -> PairedSampledZResult:
    """One-sided paired sampled Z test from BBRL Appendix C.

    The two score vectors must refer to the same ordered MDP sample. The
    original appendix uses N in the denominator of the squared-deviation
    average and requires N >= 30 for its sigma approximation. It specifies
    H0: mu_d=0 versus H_alpha: mu_d>0 and Z_alpha=1.645 at 95% confidence.
    This function supports alpha=0.05 only because that is the stated
    benchmark decision threshold; it does not silently substitute a t-test.
    """
    if len(scores_a) != len(scores_b):
        raise ValueError("paired score vectors must have identical lengths")
    if isinstance(minimum_n, bool) or not isinstance(minimum_n, int) or minimum_n < 1:
        raise ValueError("minimum_n must be a positive integer")
    if len(scores_a) < minimum_n:
        raise ValueError(f"at least {minimum_n} paired MDP scores are required")
    if not math.isclose(float(alpha), 0.05, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("BBRL Appendix C specifies the 95% one-sided test (alpha=0.05)")
    a = [float(x) for x in scores_a]
    b = [float(x) for x in scores_b]
    if any(not math.isfinite(x) for x in a + b):
        raise ValueError("scores must be finite")
    differences = [x - y for x, y in zip(a, b)]
    n = len(differences)
    mean = math.fsum(differences) / n
    variance = math.fsum((d - mean) ** 2 for d in differences) / n
    std = math.sqrt(variance)
    critical = 1.645
    if std == 0.0:
        z = math.inf if mean > 0 else (-math.inf if mean < 0 else 0.0)
    else:
        z = mean / (std / math.sqrt(n))
    p_value = 0.0 if z == math.inf else (1.0 if z == -math.inf else 0.5 * math.erfc(z / math.sqrt(2.0)))
    significant = z >= critical
    if significant:
        interpretation = "A has significantly higher mean score than B under the one-sided paired sampled Z test."
    else:
        interpretation = "No significant evidence that A has higher mean score than B under the one-sided paired sampled Z test."
    return PairedSampledZResult(
        n=n,
        mean_difference=mean,
        population_variance_difference=variance,
        standard_deviation_difference=std,
        z_statistic=z,
        critical_value=critical,
        one_sided_p_value=p_value,
        alpha=0.05,
        significant_a_better=significant,
        interpretation=interpretation,
    )
