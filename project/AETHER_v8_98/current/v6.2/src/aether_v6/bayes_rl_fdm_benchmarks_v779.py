"""Canonical BBRL 2016 Flat-Dirichlet-Multinomial benchmark distributions.

The task definitions transcribe Appendix B of Castronovo et al. (2016).
State/action indices are represented internally as zero-based, while the
published equations use one-based indices. Inaccurate-prior experiments use
the paper's uniform FDM prior (all transition concentrations equal one);
the test-MDP distribution remains the task's structured FDM distribution.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Sequence

Matrix = tuple[tuple[tuple[float, ...], ...], ...]


@dataclass(frozen=True)
class FDMDistribution:
    name: str
    initial_state: int
    transition_concentrations: Matrix  # [state][action][next_state]
    rewards: Matrix                    # [state][action][next_state]

    def __post_init__(self) -> None:
        n = len(self.transition_concentrations)
        if not self.name or n < 1 or not 0 <= self.initial_state < n:
            raise ValueError("invalid FDM name, state count, or initial state")
        if len(self.rewards) != n:
            raise ValueError("reward and transition state counts differ")
        n_actions = len(self.transition_concentrations[0])
        if n_actions < 1:
            raise ValueError("FDM must have at least one action")
        for s, (alpha_actions, reward_actions) in enumerate(
            zip(self.transition_concentrations, self.rewards)
        ):
            if len(alpha_actions) != n_actions or len(reward_actions) != n_actions:
                raise ValueError(f"inconsistent action count at state {s}")
            for a, (alpha_row, reward_row) in enumerate(zip(alpha_actions, reward_actions)):
                if len(alpha_row) != n or len(reward_row) != n:
                    raise ValueError(f"row dimension mismatch at ({s},{a})")
                if any(not math.isfinite(x) or x < 0 for x in alpha_row):
                    raise ValueError(f"invalid Dirichlet concentration at ({s},{a})")
                if math.fsum(alpha_row) <= 0:
                    raise ValueError(f"Dirichlet row ({s},{a}) has empty support")
                if any(not math.isfinite(x) for x in reward_row):
                    raise ValueError(f"non-finite reward at ({s},{a})")

    @property
    def n_states(self) -> int:
        return len(self.transition_concentrations)

    @property
    def n_actions(self) -> int:
        return len(self.transition_concentrations[0])

    def sample_transition_model(self, seed: int) -> Matrix:
        """Sample independent transition rows; zero-alpha outcomes stay impossible."""
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise ValueError("seed must be a nonnegative integer")
        rng = random.Random(seed)
        rows = []
        for state_rows in self.transition_concentrations:
            sampled_actions = []
            for alpha in state_rows:
                draws = [rng.gammavariate(x, 1.0) if x > 0 else 0.0 for x in alpha]
                total = math.fsum(draws)
                if not math.isfinite(total) or total <= 0:
                    raise ArithmeticError("Dirichlet sampler produced an invalid row")
                sampled_actions.append(tuple(x / total for x in draws))
            rows.append(tuple(sampled_actions))
        return tuple(rows)

    def as_dict(self) -> dict:
        return {
            "name": self.name,
            "n_states": self.n_states,
            "n_actions": self.n_actions,
            "initial_state": self.initial_state,
            "transition_concentrations": self.transition_concentrations,
            "rewards": self.rewards,
        }


def _freeze3(values: Sequence[Sequence[Sequence[float]]]) -> Matrix:
    return tuple(tuple(tuple(float(x) for x in row) for row in actions) for actions in values)


def _zeros(n_states: int, n_actions: int):
    return [[[0.0 for _ in range(n_states)] for _ in range(n_actions)] for _ in range(n_states)]


def generalised_chain() -> FDMDistribution:
    n, actions = 5, 3
    alpha, rewards = _zeros(n, actions), _zeros(n, actions)
    rows = (
        (1, 1, 0, 0, 0),
        (1, 0, 1, 0, 0),
        (1, 0, 0, 1, 0),
        (1, 0, 0, 0, 1),
        (1, 1, 0, 0, 1),
    )
    for s in range(n):
        for a in range(actions):
            alpha[s][a] = list(rows[s])
            for nxt in range(n):
                rewards[s][a][nxt] = 2.0 if nxt == 0 else (10.0 if nxt == 4 else 0.0)
    return FDMDistribution("GENERALIZED_CHAIN", 0, _freeze3(alpha), _freeze3(rewards))


def generalised_double_loop() -> FDMDistribution:
    n, actions = 9, 2
    alpha, rewards = _zeros(n, actions), _zeros(n, actions)
    rows = (
        (0, 1, 0, 0, 0, 1, 0, 0, 0),
        (0, 0, 1, 0, 0, 0, 0, 0, 0),
        (0, 0, 0, 1, 0, 0, 0, 0, 0),
        (0, 0, 0, 0, 1, 0, 0, 0, 0),
        (1, 0, 0, 0, 0, 0, 0, 0, 0),
        (1, 0, 0, 0, 0, 0, 1, 0, 0),
        (1, 0, 0, 0, 0, 0, 0, 1, 0),
        (1, 0, 0, 0, 0, 0, 0, 0, 1),
        (1, 0, 0, 0, 0, 0, 0, 0, 0),
    )
    for s in range(n):
        for a in range(actions):
            alpha[s][a] = list(rows[s])
            if s == 4:
                rewards[s][a][0] = 1.0
            elif s == 8:
                rewards[s][a][0] = 2.0
    return FDMDistribution("GENERALIZED_DOUBLE_LOOP", 0, _freeze3(alpha), _freeze3(rewards))


def grid_distribution() -> FDMDistribution:
    """BBRL 5x5 grid, including goal-edge reset transitions to state 1."""
    n, actions = 25, 4
    alpha, rewards = _zeros(n, actions), _zeros(n, actions)
    # Published action order: up, down, left, right.
    deltas = ((-1, 0), (1, 0), (0, -1), (0, 1))
    for row in range(1, 6):
        for col in range(1, 6):
            state = 5 * (row - 1) + col - 1
            for action, (dr, dc) in enumerate(deltas):
                alpha[state][action][state] = 1.0  # failed move / stay
                nr, nc = row + dr, col + dc
                if (row, col, action) == (4, 5, 1):
                    alpha[state][action][0] = 1.0
                    rewards[state][action][0] = 10.0
                elif (row, col, action) == (5, 4, 3):
                    alpha[state][action][0] = 1.0
                    rewards[state][action][0] = 10.0
                elif 1 <= nr <= 5 and 1 <= nc <= 5:
                    nxt = 5 * (nr - 1) + nc - 1
                    alpha[state][action][nxt] = 1.0
    return FDMDistribution("GRID_5X5", 0, _freeze3(alpha), _freeze3(rewards))


def inaccurate_uniform_prior(task: FDMDistribution) -> FDMDistribution:
    """The paper's inaccurate prior: every transition has concentration one."""
    alpha = tuple(
        tuple(tuple(1.0 for _ in range(task.n_states)) for _ in range(task.n_actions))
        for _ in range(task.n_states)
    )
    return FDMDistribution(
        f"{task.name}_UNIFORM_INACCURATE_PRIOR",
        task.initial_state,
        alpha,
        task.rewards,
    )


def benchmark_pair(name: str, prior_case: str = "accurate") -> tuple[FDMDistribution, FDMDistribution]:
    """Return (prior distribution, test distribution) for a BBRL task.

    For accurate, prior == test. For inaccurate, prior is uniform FDM while
    test remains the structured task distribution.
    """
    key = name.strip().lower().replace("-", "_").replace(" ", "_")
    builders = {
        "gc": generalised_chain,
        "generalised_chain": generalised_chain,
        "generalized_chain": generalised_chain,
        "gdl": generalised_double_loop,
        "generalised_double_loop": generalised_double_loop,
        "generalized_double_loop": generalised_double_loop,
        "grid": grid_distribution,
        "grid_5x5": grid_distribution,
    }
    if key not in builders:
        raise ValueError(f"unknown BBRL benchmark: {name}")
    test = builders[key]()
    case = prior_case.strip().lower()
    if case == "accurate":
        return test, test
    if case == "inaccurate":
        return inaccurate_uniform_prior(test), test
    raise ValueError("prior_case must be 'accurate' or 'inaccurate'")
