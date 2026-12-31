"""AETHER Track B v4: complementary-information metareasoning benchmark.

The benchmark is intentionally finite and exactly auditable. A project has a
latent quality regime Z (high/low), a latent d-bit state, one screening query,
and d noisy diagnostic queries. The terminal action predicts the parity of
those d bits. Until all diagnostics are observed, an unobserved fair bit makes
terminal parity accuracy exactly 1/2. This creates a genuine multi-step value
of computation while keeping exact dynamic programming feasible.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Optional

Q_HIGH = 0.99
Q_LOW = 0.51
SCREEN_SENSITIVITY = 0.95
N_DIAGNOSTICS = 2
COMPUTE_COST = 0.03


def diagnostic_bias(high: bool) -> float:
    q = Q_HIGH if high else Q_LOW
    return 2.0 * q - 1.0


def posterior_high(screen_positive: bool, prior_high: float = 0.5) -> float:
    """Bayesian P(Z=high | screen), with symmetric sensitivity/specificity."""
    p_pos_h = SCREEN_SENSITIVITY
    p_pos_l = 1.0 - SCREEN_SENSITIVITY
    if screen_positive:
        num = prior_high * p_pos_h
        den = num + (1.0 - prior_high) * p_pos_l
    else:
        num = prior_high * (1.0 - p_pos_h)
        den = num + (1.0 - prior_high) * (1.0 - p_pos_l)
    return num / den if den else prior_high


def incremental_terminal_value(p_high: float, d: int = N_DIAGNOSTICS) -> float:
    """Expected gain over chance accuracy after all d noisy bit tests."""
    return 0.5 * (
        p_high * diagnostic_bias(True) ** d
        + (1.0 - p_high) * diagnostic_bias(False) ** d
    )


def terminal_accuracy(p_high: float, d: int = N_DIAGNOSTICS) -> float:
    return 0.5 + incremental_terminal_value(p_high, d)


def exact_reference_values() -> dict[str, float]:
    """Exact one-project values for prior P(high)=1/2 and three queries."""
    p0 = 0.5
    p_plus = 0.5
    p_minus = 0.5
    p_h_plus = posterior_high(True, p0)
    p_h_minus = posterior_high(False, p0)
    full = p_plus * terminal_accuracy(p_h_plus) + p_minus * terminal_accuracy(p_h_minus)
    # Full Bayesian adaptation has to screen first, then make both diagnostics.
    # A depth-1 or depth-2 plan cannot complete the parity decision.
    b1 = 0.5
    depth2 = 0.5
    perfect_information = 1.0
    evpi = perfect_information - full
    r_comp_b1 = full - b1
    r_total_b1 = perfect_information - b1
    # Stop after a negative screen when expected gain is below the cost of the
    # two remaining diagnostic computations.
    stop_threshold = 2.0 * COMPUTE_COST
    stop_net = (
        0.5 * (terminal_accuracy(p_h_plus) - 3 * COMPUTE_COST)
        + 0.5 * (0.5 - COMPUTE_COST)
    )
    fixed_net = full - 3 * COMPUTE_COST
    return {
        "p_high_given_positive": p_h_plus,
        "p_high_given_negative": p_h_minus,
        "value_full_plan": full,
        "value_b1": b1,
        "value_depth2": depth2,
        "value_perfect_information": perfect_information,
        "evpi": evpi,
        "r_comp_b1": r_comp_b1,
        "r_total_b1": r_total_b1,
        "decomposition_closure": evpi + r_comp_b1 - r_total_b1,
        "positive_screen_gain": incremental_terminal_value(p_h_plus),
        "negative_screen_gain": incremental_terminal_value(p_h_minus),
        "stop_threshold": stop_threshold,
        "fixed_budget_net_utility": fixed_net,
        "adaptive_stopping_net_utility": stop_net,
        "adaptive_stopping_net_advantage": stop_net - fixed_net,
        "adaptive_expected_compute": 2.0,
        "fixed_expected_compute": 3.0,
    }


@dataclass(frozen=True)
class SingleProjectState:
    screened: bool = False
    screen_positive: Optional[bool] = None
    diagnostics_done: int = 0


def terminal_value(state: SingleProjectState) -> float:
    if state.diagnostics_done < N_DIAGNOSTICS:
        return 0.5
    p_h = 0.5 if not state.screened else posterior_high(bool(state.screen_positive))
    return terminal_accuracy(p_h)


def exact_metalevel_value(state: SingleProjectState, remaining: int) -> float:
    """Exact Bellman value of the remaining-query metalevel problem.

    Query outcomes for each diagnostic do not change expected parity accuracy
    because the underlying bit is fair and the symmetric channel has a fixed
    reliability. Screening does change the posterior over diagnostic quality.
    """
    @lru_cache(maxsize=None)
    def value(s: SingleProjectState, r: int) -> float:
        best = terminal_value(s)  # stop now
        if r <= 0:
            return best
        if not s.screened:
            # The diagnostic interface is gated by this setup/screen query.
            # P(screen +)=1/2 under the declared symmetric prior.
            plus = SingleProjectState(True, True, s.diagnostics_done)
            minus = SingleProjectState(True, False, s.diagnostics_done)
            best = max(best, 0.5 * value(plus, r - 1) + 0.5 * value(minus, r - 1))
        elif s.diagnostics_done < N_DIAGNOSTICS:
            nxt = SingleProjectState(True, s.screen_positive, s.diagnostics_done + 1)
            # Integrate the two equally likely diagnostic outcomes; expected
            # terminal value is outcome-invariant for this symmetric parity task.
            best = max(best, value(nxt, r - 1))
        return best
    return value(state, remaining)


def exact_depth_limited_value(depth: int) -> float:
    return exact_metalevel_value(SingleProjectState(), depth)


def adaptive_stopping_policy(screen_positive: bool, compute_cost: float = COMPUTE_COST) -> bool:
    """Whether to spend the two diagnostic queries after observing the screen."""
    p_h = posterior_high(screen_positive)
    return incremental_terminal_value(p_h) > 2.0 * compute_cost


def simulate_single_episode(seed: int, force_full: bool = True) -> tuple[int, int, int]:
    """Return (correct, computations_used, latent_high) for a real episode."""
    import random
    rng = random.Random(seed)
    high = rng.random() < 0.5
    screen_positive = rng.random() < (SCREEN_SENSITIVITY if high else 1.0 - SCREEN_SENSITIVITY)
    use_diagnostics = force_full or adaptive_stopping_policy(screen_positive)
    if not use_diagnostics:
        # An uncompleted parity problem has a fair posterior; random tie-break.
        true_bits = [rng.randrange(2) for _ in range(N_DIAGNOSTICS)]
        guess = rng.randrange(2)
        return int(guess == (true_bits[0] ^ true_bits[1])), 1, int(high)
    q = Q_HIGH if high else Q_LOW
    bits = [rng.randrange(2) for _ in range(N_DIAGNOSTICS)]
    errors = [int(rng.random() >= q) for _ in range(N_DIAGNOSTICS)]
    observed = [bits[i] ^ errors[i] for i in range(N_DIAGNOSTICS)]
    correct = int((observed[0] ^ observed[1]) == (bits[0] ^ bits[1]))
    return correct, 3, int(high)
