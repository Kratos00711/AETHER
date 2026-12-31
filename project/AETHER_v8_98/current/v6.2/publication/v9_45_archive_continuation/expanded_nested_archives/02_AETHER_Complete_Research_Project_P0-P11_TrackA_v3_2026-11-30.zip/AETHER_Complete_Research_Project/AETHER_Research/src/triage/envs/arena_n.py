"""Arena-N: asynchronous boss-versus-player decision testbed (TRIAGE P3).

The environment is a transparent finite-state abstraction, not a game-engine
reimplementation. Opponent/player actions are sampled from a policy library;
the boss observes state and learns a contextual response model indexed by its
own action. The action-conditioned response is essential for prediction value.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping, Sequence
import math
import random

BOSS_ACTIONS = ("QuickAttack", "HeavyAttack", "AreaAttack", "Dodge", "Block", "Reposition")
PLAYER_ACTIONS = ("LightAttack", "HeavyAttack", "Dodge", "Block", "Retreat")

# Boss-perspective utility. Each row has a distinct response profile; no row
# componentwise dominates all alternatives.
PAYOFF = (
    (2.0, 1.0, -1.5, -1.0, -2.0),   # QuickAttack: punishes light/heavy commitment
    (4.0, 3.0, -3.0, 0.0, -2.0),    # HeavyAttack: high reward, punishable by dodge
    (1.0, 2.0, 1.5, -2.0, 0.0),     # AreaAttack: catches dodge, blocked
    (-1.0, -2.0, 3.0, 1.0, 2.0),    # Dodge: exploits attacks / retreat
    (-2.0, -1.0, 0.0, 3.0, 1.0),    # Block: exploits attacks
    (0.0, -1.0, 1.0, 0.0, 3.0),     # Reposition: exploits retreat
)

POLICY_NAMES = (
    "aggressive", "defensive", "evasive", "mixed_stochastic", "random_legal",
    "pattern_non_markov", "cycle_non_markov", "reactive_counter",
    "reactive_mirror", "shift_aggressive_to_evasive", "shift_defensive_to_aggressive",
    "heldout_unseen", "test_sparse_counter", "test_guarded_reactive",
    "test_switchback", "test_state_aware",
)


@dataclass(frozen=True, slots=True)
class ArenaState:
    boss_hp: int = 10
    player_hp: int = 10
    distance: int = 1                 # 0 close, 1 medium, 2 far
    cooldown: int = 0
    windup: int = 0
    phase: int = 0
    tick: int = 0
    boss_last_action: int = -1
    player_last_action: int = -1

    def __post_init__(self) -> None:
        integer_fields = (self.boss_hp, self.player_hp, self.distance, self.cooldown,
                          self.windup, self.phase, self.tick, self.boss_last_action,
                          self.player_last_action)
        if any(isinstance(x, bool) or not isinstance(x, int) for x in integer_fields):
            raise ValueError("ArenaState fields must be integers")
        if not (0 <= self.boss_hp <= 10 and 0 <= self.player_hp <= 10):
            raise ValueError("HP must be in [0, 10]")
        if self.distance not in (0, 1, 2):
            raise ValueError("distance must be 0, 1, or 2")
        if min(self.cooldown, self.windup, self.phase, self.tick) < 0:
            raise ValueError("counters must be non-negative")
        if self.boss_last_action not in (-1, *range(6)) or self.player_last_action not in (-1, *range(5)):
            raise ValueError("last action index out of range")


def _normalise(xs: Sequence[float]) -> tuple[float, ...]:
    vals = tuple(float(x) for x in xs)
    if not vals or any(not math.isfinite(x) or x < 0 for x in vals) or sum(vals) <= 0:
        raise ValueError("probabilities must be finite, non-negative, and have positive sum")
    s = sum(vals)
    return tuple(x / s for x in vals)


def player_policy_distribution(
    policy: str, state: ArenaState, boss_action: int, *,
    episode_step: int | None = None, shift_at: int = 5,
) -> tuple[float, ...]:
    """Return P(player action | context, boss action) for a named policy."""
    if policy not in POLICY_NAMES:
        raise ValueError(f"unknown player policy: {policy}")
    if isinstance(boss_action, bool) or boss_action not in range(6):
        raise ValueError("boss_action must be in [0, 5]")
    t = state.tick if episode_step is None else episode_step
    base = {
        "aggressive": (0.55, 0.30, 0.05, 0.05, 0.05),
        "defensive": (0.10, 0.05, 0.10, 0.65, 0.10),
        "evasive": (0.05, 0.05, 0.20, 0.10, 0.60),
        "mixed_stochastic": (0.25, 0.20, 0.20, 0.20, 0.15),
        # Weighted random over legal moves; intentionally not uniform so the
        # prediction-relevance test remains identifiable.
        "random_legal": (0.15, 0.25, 0.15, 0.10, 0.35),
        "pattern_non_markov": ((0.70,0.05,0.05,0.10,0.10) if t % 2 == 0 else
                               (0.05,0.65,0.10,0.10,0.10)),
        "cycle_non_markov": tuple(0.70 if i == (t % 5) else 0.075 for i in range(5)),
        "reactive_counter": (0.02,0.03,0.75,0.10,0.05) if boss_action in (0,1,2) else
                            (0.05,0.05,0.10,0.10,0.65),
        "reactive_mirror": (0.65,0.10,0.05,0.10,0.05) if boss_action in (0,2) else
                           (0.05,0.65,0.10,0.10,0.05),
        "heldout_unseen": (0.05,0.45,0.05,0.05,0.45),
        # Confirmatory-only policies. These are intentionally absent from all
        # P0-P7 development policy libraries and are frozen in the P8 split.
        "test_sparse_counter": (0.12,0.08,0.34,0.18,0.30),
        "test_guarded_reactive": (0.08,0.07,0.18,0.57,0.12),
        "test_switchback": (0.20,0.20,0.20,0.20,0.20),
        "test_state_aware": (0.35,0.20,0.15,0.15,0.15),
    }
    if policy == "shift_aggressive_to_evasive":
        return _normalise(base["aggressive"] if t < shift_at else base["evasive"])
    if policy == "shift_defensive_to_aggressive":
        return _normalise(base["defensive"] if t < shift_at else base["aggressive"])
    if policy == "test_sparse_counter":
        if boss_action in (0, 1):
            return _normalise((0.05, 0.05, 0.68, 0.12, 0.10))
        if boss_action == 2:
            return _normalise((0.08, 0.07, 0.12, 0.08, 0.65))
        return _normalise((0.18, 0.12, 0.15, 0.15, 0.40))
    if policy == "test_guarded_reactive":
        if boss_action in (0, 1, 2):
            return _normalise((0.04, 0.06, 0.12, 0.68, 0.10))
        return _normalise((0.30, 0.20, 0.10, 0.30, 0.10))
    if policy == "test_switchback":
        if t < shift_at:
            return _normalise(base["aggressive"])
        if t < 2 * shift_at:
            return _normalise(base["evasive"])
        return _normalise(base["defensive"])
    if policy == "test_state_aware":
        if state.player_hp <= 5:
            return _normalise((0.02, 0.03, 0.10, 0.15, 0.80))
        if boss_action in (1, 2):
            return _normalise((0.05, 0.05, 0.75, 0.10, 0.15))
        return _normalise((0.55, 0.20, 0.08, 0.07, 0.20))
    probs = base[policy]
    # Mild state dependence prevents a stationary one-dimensional policy
    # label from being equivalent to an action-independent scripted opponent.
    if policy in ("aggressive", "defensive", "evasive", "mixed_stochastic", "heldout_unseen"):
        if state.player_hp <= 3:
            mutable = list(probs)
            mutable[4] += 0.10
            mutable[0] = max(0.0, mutable[0] - 0.10)
            probs = mutable
    return _normalise(probs)


def legal_boss_actions(state: ArenaState) -> tuple[int, ...]:
    """State-dependent legal actions; wind-up restricts the action set."""
    if state.boss_hp <= 0 or state.player_hp <= 0:
        return ()
    if state.windup > 0:
        return (3, 4)  # Dodge or Block while recovering from a committed action
    if state.cooldown > 0:
        return (0, 2, 3, 4, 5)
    return tuple(range(6))


def transition_state(state: ArenaState, boss_action: int, player_action: int) -> tuple[ArenaState, float, bool]:
    """Pure deterministic state transition used by simulation and exact planning."""
    if boss_action not in range(6) or player_action not in range(5):
        raise ValueError("action index out of range")
    reward = float(PAYOFF[boss_action][player_action])
    boss_damage = 1 if player_action in (0, 1) else 0
    player_damage = 1 if reward >= 2.0 else 0
    boss_hp = max(0, state.boss_hp - boss_damage)
    player_hp = max(0, state.player_hp - player_damage)
    delta = -1 if boss_action in (0, 1, 2) else (1 if boss_action == 5 else 0)
    distance = min(2, max(0, state.distance + delta))
    duration = {0:1, 1:2, 2:2, 3:1, 4:1, 5:2}[boss_action]
    cooldown = 1 if boss_action in (1, 2, 5) else max(0, state.cooldown - 1)
    windup = 1 if boss_action in (1, 2, 5) else max(0, state.windup - 1)
    nxt = ArenaState(boss_hp, player_hp, distance, cooldown, windup,
                     state.phase + int(player_hp <= 5), state.tick + duration,
                     boss_action, player_action)
    return nxt, reward, boss_hp == 0 or player_hp == 0


@dataclass(frozen=True, slots=True)
class ArenaStep:
    state: ArenaState
    boss_action: int
    player_action: int
    reward: float
    done: bool


@dataclass
class ArenaDuel:
    policy: str
    seed: int = 0
    shift_at: int | None = None
    state: ArenaState = field(default_factory=ArenaState)

    def __post_init__(self) -> None:
        if self.policy not in POLICY_NAMES:
            raise ValueError(f"unknown policy {self.policy}")
        self._rng = random.Random(self.seed)
        if self.shift_at is None:
            self.shift_at = self._rng.randint(3, 8)
        elif isinstance(self.shift_at, bool) or not isinstance(self.shift_at, int) or self.shift_at < 1:
            raise ValueError("shift_at must be a positive integer or None")

    def step(self, boss_action: int) -> ArenaStep:
        legal = legal_boss_actions(self.state)
        if boss_action not in legal:
            raise ValueError(f"illegal boss action {boss_action}; legal={legal}")
        probs = player_policy_distribution(self.policy, self.state, boss_action, shift_at=self.shift_at)
        u = self._rng.random()
        cumulative = 0.0
        player_action = len(probs) - 1
        for i, p in enumerate(probs):
            cumulative += p
            if u < cumulative:
                player_action = i
                break
        new_state, reward, done = transition_state(self.state, boss_action, player_action)
        self.state = new_state
        return ArenaStep(new_state, boss_action, player_action, reward, done)


@dataclass(frozen=True, slots=True)
class DeadlineEvent:
    tick: int
    agent_id: int
    requested: bool
    served: bool
    action: int
    deadline_miss: bool
    fallback: str
    reward: float = 0.0


class ArenaN:
    """N independent duels with asynchronous decision readiness and hard deadlines."""

    def __init__(self, policies: Sequence[str], seed: int = 0, deadline_budget: int = 1,
                 agent_seeds: Sequence[int] | None = None):
        if not policies:
            raise ValueError("ArenaN requires at least one agent")
        if (isinstance(deadline_budget, bool) or not isinstance(deadline_budget, int)
                or deadline_budget < 0):
            raise ValueError("deadline_budget must be a non-negative integer")
        if agent_seeds is not None:
            if len(agent_seeds) != len(policies) or any(
                isinstance(x, bool) or not isinstance(x, int) for x in agent_seeds
            ):
                raise ValueError("agent_seeds must contain one integer seed per policy")
            self.duels = [ArenaDuel(p, int(agent_seeds[i])) for i, p in enumerate(policies)]
        else:
            # Backwards-compatible seed mapping for P3 and historical runs.
            self.duels = [ArenaDuel(p, seed + i * 104729) for i, p in enumerate(policies)]
        from triage.models.dirichlet_model import DirichletOpponentModel
        self.models = [DirichletOpponentModel() for _ in policies]
        self.next_ready = [0] * len(policies)
        self.cached_actions = [0] * len(policies)
        self.last_served_tick = [-1] * len(policies)
        self.tick_index = 0
        self.deadline_budget = deadline_budget
        self.events: list[DeadlineEvent] = []

    @property
    def n_agents(self) -> int:
        return len(self.duels)

    def ready_agents(self) -> tuple[int, ...]:
        return tuple(i for i, t in enumerate(self.next_ready) if t <= self.tick_index
                     and self.duels[i].state.boss_hp > 0 and self.duels[i].state.player_hp > 0)

    def tick(self, decisions: Mapping[int, int], *, served_limit: int | None = None) -> tuple[DeadlineEvent, ...]:
        ready = self.ready_agents()
        if served_limit is not None and (
            isinstance(served_limit, bool) or not isinstance(served_limit, int)
        ):
            raise ValueError("served_limit must be an integer or None")
        limit = min(len(ready), self.deadline_budget) if served_limit is None else max(0, min(len(ready), served_limit))
        # The decision mapping's insertion order expresses the scheduler's
        # priority order; only explicitly selected, currently-ready agents
        # consume the service budget.
        requested = [int(i) for i in decisions if i in ready]
        served = set(requested[:limit])
        events = []
        for i in ready:
            if i in served and i in decisions:
                action = int(decisions[i])
                fallback = "none"
                missed = False
            else:
                action = self.cached_actions[i]
                fallback = "cached_plan" if self.duels[i].state.boss_last_action >= 0 else "greedy"
                missed = True
            legal = legal_boss_actions(self.duels[i].state)
            if action not in legal:
                action = legal[0]
                fallback = "greedy_legal"
                missed = True
            result = self.duels[i].step(action)
            if not missed:
                self.last_served_tick[i] = self.tick_index
            self.models[i].update(result.boss_action, result.player_action)
            self.cached_actions[i] = action
            self.next_ready[i] = self.tick_index + ({0:1,1:2,2:2,3:1,4:1,5:2}[action])
            event = DeadlineEvent(self.tick_index, i, True, not missed, action, missed,
                                  fallback, float(result.reward))
            events.append(event)
            self.events.append(event)
        self.tick_index += 1
        return tuple(events)
