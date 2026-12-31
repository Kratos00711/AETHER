"""Source-grounded Double-loop benchmark domain for BAMCP (v7.64).

The environment is the deterministic 9-state / 2-action Loop MDP reproduced
as Figure 9(a) in Guez, Silver & Dayan (2013), from Strens (2000). State 0 is
the shared start. Action 0 ('a') traverses the right loop and yields reward 1
on return; action 1 ('b') traverses the left loop and yields reward 2 on return.
At left-loop states 5, 6, and 7, action 'a' returns to state 0; 'b' continues.

The Bayesian agent's transition prior is an independent symmetric
Dirichlet-Multinomial for each state-action row, with each of the 9
components equal to alpha=1/|S|. A root-sampled model is held fixed for one
simulation; rows are drawn lazily and cached only when visited.

Important boundary: the source paper specifies the deterministic true MDP,
known state-action reward function, and Dirichlet prior. This module is a
domain/prior implementation, not a full reproduction of the paper's C++
BAMCP, rollout learner, 0.25 s/step planning sweep, or aggregate 387.6 +/-
1.5 return result. The reward API accepts a successor for integration
convenience, but R(s,a) is independent of that sampled successor.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Iterable

STATE_COUNT = 9
ACTION_COUNT = 2
START_STATE = 0
ACTION_A = 0
ACTION_B = 1
DISCOUNT = 0.95
ENVIRONMENT_STEPS = 1000
DIRICHLET_COMPONENT_ALPHA = 1.0 / STATE_COUNT

# Deterministic true dynamics transcribed from Figure 9(a), JAIR 48 (2013),
# p. 867, cross-checked against Strens (1999) Figure 4.3 and its text.
# Rows are indexed [state][action] -> (next_state, reward).
TRUE_TRANSITIONS: tuple[tuple[tuple[int, float], ...], ...] = (
    ((1, 0.0), (5, 0.0)),  # 0: choose right loop (a) or left loop (b)
    ((2, 0.0), (2, 0.0)),  # 1
    ((3, 0.0), (3, 0.0)),  # 2
    ((4, 0.0), (4, 0.0)),  # 3
    ((0, 1.0), (0, 1.0)),  # 4: right loop reward
    ((0, 0.0), (6, 0.0)),  # 5: a returns; b continues left loop
    ((0, 0.0), (7, 0.0)),  # 6
    ((0, 0.0), (8, 0.0)),  # 7
    ((0, 2.0), (0, 2.0)),  # 8: left loop reward
)


@dataclass(frozen=True)
class DoubleLoopSpec:
    gamma: float = DISCOUNT
    environment_steps: int = ENVIRONMENT_STEPS
    prior_component_alpha: float = DIRICHLET_COMPONENT_ALPHA
    start_state: int = START_STATE

    def __post_init__(self) -> None:
        if not math.isfinite(self.gamma) or not 0.0 <= self.gamma < 1.0:
            raise ValueError("gamma must be finite and in [0, 1)")
        if isinstance(self.environment_steps, bool) or not isinstance(self.environment_steps, int) or self.environment_steps < 1:
            raise ValueError("environment_steps must be a positive integer")
        if not math.isfinite(self.prior_component_alpha) or self.prior_component_alpha <= 0:
            raise ValueError("prior_component_alpha must be finite and positive")
        if self.start_state != START_STATE:
            raise ValueError("the source benchmark starts at state 0")


def legal_actions(state: int) -> tuple[int, int]:
    _check_state(state)
    return (ACTION_A, ACTION_B)


def _check_state(state: int) -> None:
    if isinstance(state, bool) or not isinstance(state, int) or not 0 <= state < STATE_COUNT:
        raise ValueError("state must be an integer in [0, 8]")


def _check_action(action: int) -> None:
    if isinstance(action, bool) or not isinstance(action, int) or action not in (ACTION_A, ACTION_B):
        raise ValueError("action must be 0 ('a') or 1 ('b')")


def true_step(state: int, action: int) -> tuple[int, float]:
    """Execute one transition in the deterministic source benchmark."""
    _check_state(state)
    _check_action(action)
    return TRUE_TRANSITIONS[state][action]


def transition_reward(state: int, action: int, next_state: int) -> float:
    """Known source reward R(s,a), represented with transition-shaped API.

    Figure 9(a) labels both actions at state 4 with reward 1 and both actions
    at state 8 with reward 2; all other state-action rewards are zero. The
    reward is therefore a known state-action reward and does not depend on
    which successor a sampled transition model happens to generate.
    """
    _check_state(state)
    _check_action(action)
    _check_state(next_state)
    if state == 4:
        return 1.0
    if state == 8:
        return 2.0
    return 0.0


def initial_transition_counts() -> tuple[tuple[tuple[int, ...], ...], ...]:
    """Zero observed-transition counts, shaped [state][action][next_state]."""
    return tuple(tuple(tuple(0 for _ in range(STATE_COUNT)) for _ in range(ACTION_COUNT))
                 for _ in range(STATE_COUNT))


def validate_transition_counts(counts: Iterable[Iterable[Iterable[int]]]) -> tuple[tuple[tuple[int, ...], ...], ...]:
    try:
        rows = tuple(tuple(tuple(row) for row in state_rows) for state_rows in counts)
    except TypeError as exc:
        raise ValueError("counts must have shape [9][2][9]") from exc
    if len(rows) != STATE_COUNT or any(len(s) != ACTION_COUNT for s in rows) or any(len(r) != STATE_COUNT for s in rows for r in s):
        raise ValueError("counts must have shape [9][2][9]")
    for state_rows in rows:
        for row in state_rows:
            for value in row:
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise ValueError("transition counts must be nonnegative integers")
    return rows


def dirichlet_parameters(counts=None, *, alpha: float = DIRICHLET_COMPONENT_ALPHA):
    """Return independent Dirichlet parameters [9][2][9] = alpha + counts."""
    if not math.isfinite(alpha) or alpha <= 0:
        raise ValueError("alpha must be finite and positive")
    c = validate_transition_counts(initial_transition_counts() if counts is None else counts)
    return tuple(tuple(tuple(alpha + n for n in row) for row in state_rows)
                 for state_rows in c)


def posterior_predictive(counts, state: int, action: int, *, alpha: float = DIRICHLET_COMPONENT_ALPHA) -> tuple[float, ...]:
    """Collapsed one-step predictive distribution for a state-action row."""
    _check_state(state)
    _check_action(action)
    params = dirichlet_parameters(counts, alpha=alpha)[state][action]
    total = math.fsum(params)
    return tuple(x / total for x in params)


def _sample_dirichlet(parameters: tuple[float, ...], rng: random.Random) -> tuple[float, ...]:
    draws = [rng.gammavariate(x, 1.0) for x in parameters]
    total = math.fsum(draws)
    if total <= 0.0 or not math.isfinite(total):
        # Extremely defensive fallback; does not alter ordinary draws.
        raise ArithmeticError("Dirichlet gamma variates had invalid total")
    return tuple(x / total for x in draws)


class LazyRootSampledModel:
    """One posterior MDP sample with lazy, per-row Dirichlet sampling.

    The sampled row is cached for the lifetime of this object, so repeated
    visits to a state-action pair in one simulation see the same transition
    probabilities. Instantiate a fresh object for every BAMCP simulation.
    """
    def __init__(self, counts=None, *, seed: int, alpha: float = DIRICHLET_COMPONENT_ALPHA):
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise ValueError("seed must be a nonnegative integer")
        if not math.isfinite(alpha) or alpha <= 0:
            raise ValueError("alpha must be finite and positive")
        self._counts = validate_transition_counts(initial_transition_counts() if counts is None else counts)
        self._alpha = alpha
        self._rng = random.Random(seed)
        self._rows: dict[tuple[int, int], tuple[float, ...]] = {}

    def row(self, state: int, action: int) -> tuple[float, ...]:
        _check_state(state)
        _check_action(action)
        key = (state, action)
        if key not in self._rows:
            params = tuple(self._alpha + n for n in self._counts[state][action])
            self._rows[key] = _sample_dirichlet(params, self._rng)
        return self._rows[key]

    def sample_next_state(self, state: int, action: int) -> int:
        probs = self.row(state, action)
        u = self._rng.random()
        cumulative = 0.0
        for next_state, probability in enumerate(probs):
            cumulative += probability
            if u < cumulative:
                return next_state
        return STATE_COUNT - 1  # roundoff-safe final category

    @property
    def sampled_rows(self) -> int:
        return len(self._rows)

    @property
    def cached_row_keys(self) -> tuple[tuple[int, int], ...]:
        return tuple(sorted(self._rows))


def run_true_policy(actions: Iterable[int], *, start_state: int = START_STATE) -> dict:
    """Execute a finite action sequence in the deterministic true MDP."""
    _check_state(start_state)
    state = start_state
    states = [state]
    rewards: list[float] = []
    for action in actions:
        next_state, reward = true_step(state, action)
        states.append(next_state)
        rewards.append(reward)
        state = next_state
    return {"states": states, "rewards": rewards, "total_reward": math.fsum(rewards)}



def fixed_loop_discounted_value(action: int, *, gamma: float = DISCOUNT) -> float:
    """Infinite-horizon discounted value from state 0 for always choosing a/b."""
    _check_action(action)
    if not math.isfinite(gamma) or not 0.0 <= gamma < 1.0:
        raise ValueError("gamma must be finite and in [0, 1)")
    reward = 1.0 if action == ACTION_A else 2.0
    return (gamma ** 4) * reward / (1.0 - gamma ** 5)


def fixed_loop_undiscounted_return(action: int, *, steps: int = ENVIRONMENT_STEPS) -> float:
    """Undiscounted return from state 0 for a fixed action over whole loops."""
    _check_action(action)
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
        raise ValueError("steps must be a nonnegative integer")
    reward = 1.0 if action == ACTION_A else 2.0
    return float((steps // 5) * reward)

def validate_source_domain() -> dict:
    """Return deterministic structural checks for the transcribed benchmark."""
    assert len(TRUE_TRANSITIONS) == 9
    assert all(len(row) == 2 for row in TRUE_TRANSITIONS)
    right = run_true_policy([ACTION_A] * 10)
    left = run_true_policy([ACTION_B] * 10)
    expected_right = [0, 1, 2, 3, 4, 0, 1, 2, 3, 4, 0]
    expected_left = [0, 5, 6, 7, 8, 0, 5, 6, 7, 8, 0]
    if right["states"] != expected_right or left["states"] != expected_left:
        raise AssertionError("loop traversal does not match the source diagram")
    if right["total_reward"] != 2.0 or left["total_reward"] != 4.0:
        raise AssertionError("loop rewards do not match source rewards per five transitions")
    if fixed_loop_undiscounted_return(ACTION_A) != 200.0 or fixed_loop_undiscounted_return(ACTION_B) != 400.0:
        raise AssertionError("1,000-step fixed-loop returns do not match the source task")
    return {
        "state_count": STATE_COUNT, "action_count": ACTION_COUNT,
        "start_state": START_STATE, "discount": DISCOUNT,
        "environment_steps": ENVIRONMENT_STEPS,
        "prior_component_alpha": DIRICHLET_COMPONENT_ALPHA,
        "prior_total_concentration_per_row": 1.0,
        "right_loop_reward_per_5_steps": 1.0,
        "left_loop_reward_per_5_steps": 2.0,
        "source_graph_checks": "PASS",
        "reward_operationalization": "known state-action reward R(s,a): 1 at state 4, 2 at state 8, otherwise 0",
        "classification": "DEVELOPMENT_DOMAIN_AND_PRIOR_VALIDATION_ONLY",
    }
