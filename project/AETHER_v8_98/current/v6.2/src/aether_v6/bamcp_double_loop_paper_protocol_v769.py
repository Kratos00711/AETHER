"""Appendix-B grounded Double-loop BAMCP reproduction contract, v7.69."""
from __future__ import annotations
from dataclasses import dataclass

PAPER_SIMULATION_RANGE = (10, 10_000)  # endpoints explicitly stated in Appendix B
PAPER_EPSILON = 0.5
PAPER_UCT_C = 3.0
PAPER_GAMMA = 0.95
PAPER_STEPS = 1000
PAPER_MEAN_RETURN = 387.6
PAPER_REPORTED_INTERVAL = 1.5

@dataclass(frozen=True)
class DoubleLoopReproductionConfig:
    simulations: int
    steps: int = PAPER_STEPS
    epsilon: float = PAPER_EPSILON
    uct_c: float = PAPER_UCT_C
    gamma: float = PAPER_GAMMA
    rollout_learning_rate: float = 0.1  # AETHER explicit engineering choice; not stated by paper
    max_depth: int = 256
    def __post_init__(self):
        if not PAPER_SIMULATION_RANGE[0] <= self.simulations <= PAPER_SIMULATION_RANGE[1]:
            raise ValueError("simulation count must lie in paper's stated [10,10000] range")
        if self.steps != PAPER_STEPS: raise ValueError("canonical Double-loop horizon is 1000")
        if self.epsilon != PAPER_EPSILON or self.uct_c != PAPER_UCT_C or self.gamma != PAPER_GAMMA:
            raise ValueError("epsilon, UCT c and gamma must match Appendix B / Section 4.1")
        if self.max_depth < 1: raise ValueError("max_depth must be positive")


def source_parity_audit() -> dict:
    return {
        "paper": "Guez, Silver & Dayan (2013), Appendix B; Section 4.1",
        "root_sampling": "implemented",
        "lazy_sampling": "implemented",
        "rollout_learning": "implemented via off-policy Q-learning updates from real observations",
        "rollout_policy_epsilon": 0.5,
        "uct_exploration_constant": 3.0,
        "simulation_range": [10, 10000],
        "environment_steps": 1000,
        "discount": 0.95,
        "learning_rate": {"value": 0.1, "status": "AETHER_ENGINEERING_SETTING_NOT_PAPER_SPECIFIED"},
        "search_depth": {"value": 256, "status": "AETHER_ENGINEERING_CAP_NOT_PAPER_SPECIFIED"},
        "author_cpp_parity": "NOT_ESTABLISHED",
        "paper_return_reproduction": "NOT_ESTABLISHED",
        "classification": "SOURCE_PARAMETER_ALIGNMENT_WITH_EXPLICIT_IMPLEMENTATION_DEVIATIONS",
    }


def development_simulation_grid() -> tuple[int, ...]:
    """Log-like development grid spanning paper endpoints; not claimed exact."""
    return (10, 30, 100, 300, 1000, 3000, 10000)
