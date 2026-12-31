"""Serializable CPU DQN worker specification for spawn isolation (v7.09).

The live PyTorch agent is constructed inside the spawned child. Only a plain
configuration, seeds, paths and ExecutionContext cross the process boundary.
GPU execution is deliberately rejected pending device-specific validation.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any


@dataclass(frozen=True)
class DQNWorkerSpec:
    config: dict[str, Any]
    agent_seed: int
    cost: float
    train_steps: int
    test_episodes: int
    evaluation_seed: int
    device: str = "cpu"
    checkpoint_load_path: str | None = None
    checkpoint_save_path: str | None = None

    def validate(self):
        if not isinstance(self.config, dict):
            raise TypeError("DQN worker config must be a plain dictionary")
        if self.device != "cpu":
            raise ValueError("spawn DQN worker currently supports CPU only; GPU semantics are unverified")
        for name, value, minimum in (("agent_seed", self.agent_seed, 0),
                                     ("train_steps", self.train_steps, 1),
                                     ("test_episodes", self.test_episodes, 1),
                                     ("evaluation_seed", self.evaluation_seed, 0)):
            if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
                raise ValueError(f"{name} must be an integer >= {minimum}")
        if (isinstance(self.cost, bool) or not isinstance(self.cost, (int, float))
                or not math.isfinite(float(self.cost)) or self.cost < 0):
            raise ValueError("cost must be a finite non-negative scalar")
        for name, path in (("checkpoint_load_path", self.checkpoint_load_path),
                           ("checkpoint_save_path", self.checkpoint_save_path)):
            if path is not None and (not isinstance(path, str) or not path):
                raise ValueError(f"{name} must be a non-empty string or None")
        return self


def run_dqn_spawn_worker(spec: DQNWorkerSpec, *, context):
    """Construct, train, evaluate and optionally checkpoint a CPU DQN in-child."""
    spec.validate()
    from .bmps_dqn_v663 import BernoulliMetaDQN, DQNConfig
    from .advanced_baseline_pipeline_v692_v693 import run_dqn_lifecycle_pipeline

    config_data = dict(spec.config)
    if "hidden_sizes" in config_data:
        config_data["hidden_sizes"] = tuple(config_data["hidden_sizes"])
    config = DQNConfig(**config_data).validate()
    if config.arms < 2:
        raise ValueError("DQN config requires at least two arms")
    agent = BernoulliMetaDQN(config, seed=spec.agent_seed, device="cpu")
    return run_dqn_lifecycle_pipeline(
        context=context, agent=agent, cost=float(spec.cost),
        train_steps=spec.train_steps, test_episodes=spec.test_episodes,
        evaluation_seed=spec.evaluation_seed,
        checkpoint_load_path=spec.checkpoint_load_path,
        checkpoint_save_path=spec.checkpoint_save_path,
    )
