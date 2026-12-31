"""Shared-computation allocation for the v4 multi-project benchmark."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Sequence
from .model import posterior_high, diagnostic_bias

@dataclass(frozen=True)
class PublicAllocationState:
    screen_positive: tuple[bool, ...]
    stakes: tuple[float, ...]


@dataclass(frozen=True)
class AllocationRoot:
    # Latent truth is held by the evaluator, never passed to a planner.
    qualities_high: tuple[bool, ...]
    screen_positive: tuple[bool, ...]
    stakes: tuple[float, ...]

    def public_view(self) -> PublicAllocationState:
        return PublicAllocationState(self.screen_positive, self.stakes)


def make_root(seed: int, n_projects: int = 4) -> AllocationRoot:
    import random
    rng = random.Random(seed)
    qualities = tuple(rng.random() < 0.5 for _ in range(n_projects))
    signals = tuple(
        rng.random() < (0.95 if qualities[i] else 0.05)
        for i in range(n_projects)
    )
    # Known heterogeneous values; identical across methods within a root.
    stakes = tuple([1.0, 1.1, 0.9, 1.2][:n_projects])
    return AllocationRoot(qualities, signals, stakes)


def equal_split_completed(n_projects: int = 4, total_budget: int = 10) -> tuple[int, ...]:
    """Equal-share, integer-round-robin allocation after one screen/project.

    The first n_projects query units screen every project. Remaining units are
    spread evenly; ties go by stable project ID. A project gains terminal value
    only when it receives both diagnostic units.
    """
    remaining = max(0, total_budget - n_projects)
    per = remaining // n_projects
    remainder = remaining % n_projects
    diagnostics = [per + (1 if i < remainder else 0) for i in range(n_projects)]
    return tuple(i for i, d in enumerate(diagnostics) if d >= 2)


def dynamic_completed(state: PublicAllocationState, total_budget: int = 10, signal_weight: float = 0.5) -> tuple[int, ...]:
    n = len(state.screen_positive)
    remaining = max(0, total_budget - n)  # all projects screened first
    slots = min(n, remaining // 2)
    scores = []
    for i, (signal, stake) in enumerate(zip(state.screen_positive, state.stakes)):
        p_h = posterior_high(signal)
        # Marginal expected reduction in terminal decision regret per full
        # two-query completion; stake converts local to aggregate value.
        prior_gain = 0.5 * (0.5 * diagnostic_bias(True) ** 2 + 0.5 * diagnostic_bias(False) ** 2)
        posterior_gain = 0.5 * (
            p_h * diagnostic_bias(True) ** 2
            + (1.0 - p_h) * diagnostic_bias(False) ** 2
        )
        score = stake * ((1.0 - signal_weight) * prior_gain + signal_weight * posterior_gain)
        scores.append((score, -i, i))
    return tuple(x[2] for x in sorted(scores, reverse=True)[:slots])


def oracle_completed(root: AllocationRoot, total_budget: int = 10) -> tuple[int, ...]:
    n = len(root.qualities_high)
    slots = min(n, max(0, total_budget - n) // 2)
    scores = []
    for i, (high, stake) in enumerate(zip(root.qualities_high, root.stakes)):
        bias = diagnostic_bias(high)
        scores.append((stake * 0.5 * bias**2, -i, i))
    return tuple(x[2] for x in sorted(scores, reverse=True)[:slots])


def fixed_prior_completed(state: PublicAllocationState, total_budget: int = 10) -> tuple[int, ...]:
    """Non-adaptive static policy, ranking only known prior expected value."""
    n = len(state.screen_positive)
    slots = min(n, max(0, total_budget - n) // 2)
    scores = []
    for i, stake in enumerate(state.stakes):
        prior_gain = stake * 0.5 * (0.5 * 0.98**2 + 0.5 * 0.02**2)
        scores.append((prior_gain, -i, i))
    return tuple(x[2] for x in sorted(scores, reverse=True)[:slots])


def normalized_return(root: AllocationRoot, completed: Sequence[int]) -> float:
    completed_set = set(completed)
    numerator = 0.0
    denominator = sum(root.stakes)
    for i, (high, stake) in enumerate(zip(root.qualities_high, root.stakes)):
        accuracy = 0.5
        if i in completed_set:
            bias = diagnostic_bias(high)
            accuracy += 0.5 * bias**2
        numerator += stake * accuracy
    return numerator / denominator


def diagnostic_step_work(root: AllocationRoot, diagnostic_counts: Sequence[int], seed: int) -> tuple[int, float]:
    """Run noisy diagnostic transitions and make terminal parity decisions.

    Each project receives a deterministic project-specific stream, so paired
    controller timings use the same latent bits/channel randomness even when
    they allocate diagnostics to different projects. The controller never
    sees the latent quality or bits; those are used only by this environment
    transition and reward function.
    """
    checksum = 0
    weighted_correct = 0.0
    total_stake = sum(root.stakes)
    for i, (high, count, stake) in enumerate(zip(root.qualities_high, diagnostic_counts, root.stakes)):
        import random
        rng = random.Random((int(seed) ^ (0x9E3779B97F4A7C15 * (i + 1))) & ((1 << 64) - 1))
        true_bits = (rng.randrange(2), rng.randrange(2))
        q = 0.99 if high else 0.51
        observed = []
        for j in range(min(2, int(count))):
            error = int(rng.random() >= q)
            value = true_bits[j] ^ error
            observed.append(value)
            checksum = ((checksum << 1) ^ value ^ true_bits[j]) & 0xFFFFFFFF
        # With fewer than two diagnostics at least one fair bit is unknown;
        # randomized terminal parity is therefore the optimal chance-level act.
        guess = (observed[0] ^ observed[1]) if len(observed) == 2 else rng.randrange(2)
        correct = int(guess == (true_bits[0] ^ true_bits[1]))
        weighted_correct += stake * correct
    return checksum, weighted_correct / total_stake


def diagnostic_counts(root: AllocationRoot, completed: Sequence[int], total_budget: int = 10) -> tuple[int, ...]:
    n = len(root.qualities_high)
    remaining = max(0, total_budget - n)
    counts = [0] * n
    for i in completed:
        counts[i] = 2
    used = 2 * len(completed)
    leftover = max(0, remaining - used)
    # Equal split leaves one diagnostic per uncompleted project; dynamic
    # allocation leaves unused units only if the budget cannot fill a pair.
    for i in range(n):
        if i not in completed and leftover > 0:
            counts[i] = 1
            leftover -= 1
    return tuple(counts)


def evaluate_allocation(root: AllocationRoot, total_budget: int = 10) -> dict[str, float | tuple[int, ...]]:
    eq = equal_split_completed(len(root.qualities_high), total_budget)
    dy = dynamic_completed(root.public_view(), total_budget)
    orc = oracle_completed(root, total_budget)
    fx = fixed_prior_completed(root.public_view(), total_budget)
    return {
        "equal_split_completed": eq,
        "dynamic_completed": dy,
        "oracle_completed": orc,
        "fixed_prior_completed": fx,
        "equal_split_return": normalized_return(root, eq),
        "dynamic_return": normalized_return(root, dy),
        "oracle_return": normalized_return(root, orc),
        "fixed_prior_return": normalized_return(root, fx),
    }
