"""Source-grounded Grid5/Grid10 benchmark environments (AETHER v7.70).

Guez, Silver & Dayan (JAIR 48, 2013), Sec. 4.1: Grid5 is 5x5 and Grid10
10x10, start and reward locations are opposite corners, cardinal actions have
p_failure=0.2, and horizons are 1000 and 2000 steps respectively. The paper
calls the transition prior Sparse Dirichlet-Multinomial (Friedman & Singer,
1999), but does not specify its support-size hyperprior in the main paper.

This module makes one explicit operational interpretation: failed actions
leave the agent in place; boundary-crossing actions also leave it in place.
On entering the reward corner, the environment emits reward 1 and returns
the agent to the reset corner immediately. The paper describes action failure
but not its lower-level transition implementation; this module interprets
failure as remaining in the same cell. Exact author-code parity remains open.
"""
from __future__ import annotations
from dataclasses import dataclass
import math, random
from typing import Iterable

UP, RIGHT, DOWN, LEFT = range(4)
ACTION_NAMES = ("up", "right", "down", "left")

@dataclass(frozen=True)
class GridSpec:
    size: int
    horizon: int
    p_failure: float = 0.2
    gamma: float = 0.95
    def __post_init__(self):
        if self.size not in (5, 10):
            raise ValueError("canonical benchmark size must be 5 or 10")
        expected = 1000 if self.size == 5 else 2000
        if self.horizon != expected:
            raise ValueError(f"source horizon for Grid{self.size} is {expected}")
        if not math.isclose(self.p_failure, 0.2):
            raise ValueError("source benchmark p_failure is 0.2")
        if not math.isclose(self.gamma, 0.95):
            raise ValueError("source benchmark gamma is 0.95")

    @property
    def state_count(self): return self.size * self.size
    @property
    def start(self): return 0
    @property
    def goal(self): return self.state_count - 1


def canonical_grid_spec(size: int) -> GridSpec:
    if size == 5: return GridSpec(5, 1000)
    if size == 10: return GridSpec(10, 2000)
    raise ValueError("only Grid5 and Grid10 are registered")

class GridWorld:
    """Deterministic-failure ground-truth grid with an explicit reward reset."""
    def __init__(self, spec: GridSpec):
        self.spec = spec
        self.state = spec.start
        self.steps = 0

    def _intended(self, state: int, action: int) -> int:
        if isinstance(state, bool) or not isinstance(state, int) or not 0 <= state < self.spec.state_count:
            raise ValueError("invalid state")
        if isinstance(action, bool) or not isinstance(action, int) or action not in range(4):
            raise ValueError("action must be in [0,3]")
        r, c = divmod(state, self.spec.size)
        dr, dc = ((-1,0),(0,1),(1,0),(0,-1))[action]
        nr, nc = r + dr, c + dc
        if not (0 <= nr < self.spec.size and 0 <= nc < self.spec.size):
            return state
        return nr * self.spec.size + nc

    def transition_outcomes(self, state: int, action: int) -> dict[tuple[int,float], float]:
        intended = self._intended(state, action)
        outcomes = {}
        if intended == self.spec.goal:
            outcomes[(self.spec.start, 1.0)] = 1.0 - self.spec.p_failure
        else:
            outcomes[(intended, 0.0)] = 1.0 - self.spec.p_failure
        if state == self.spec.goal:
            # Goal is transient in the environment; this branch is retained
            # only to make the full 25-state index space total.
            outcomes[(self.spec.start, 1.0)] = 1.0
        else:
            outcomes[(state, 0.0)] = outcomes.get((state,0.0),0.0) + self.spec.p_failure
        return outcomes

    def transition_distribution(self, state: int, action: int) -> dict[int, float]:
        out = {}
        for (nxt, _reward), probability in self.transition_outcomes(state, action).items():
            out[nxt] = out.get(nxt,0.0)+probability
        return out

    def step(self, action: int, rng: random.Random) -> tuple[int, float, bool]:
        old = self.state
        if old == self.spec.goal:  # transient reward state in the indexed MDP
            reward, nxt = 1.0, self.spec.start
        else:
            intended = self._intended(old, action)
            failed = rng.random() < self.spec.p_failure
            candidate = old if failed else intended
            reward = 1.0 if candidate == self.spec.goal else 0.0
            nxt = self.spec.start if candidate == self.spec.goal else candidate
        self.state = nxt
        self.steps += 1
        return nxt, reward, self.steps >= self.spec.horizon

    def reset(self):
        self.state, self.steps = self.spec.start, 0
