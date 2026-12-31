"""Exact-DP decision and explicit DQN lifecycle pipelines (v6.92-v6.93).

The Exact-DP wrapper measures a solver decision only; it does not label that
call as an environment episode. The DQN wrapper measures the actual training
and held-out evaluation calls separately. Neither wrapper creates experiment
seeds or claims author-code reproduction.
"""
from __future__ import annotations

import hashlib
import json
import numpy as np

from .baseline_instrumentation_v668 import ExecutionContext
from .comparator_pipeline_v680 import PhaseCall, PhaseMeasurement, PipelinePlan, run_comparator_pipeline


def seed_manifest_sha256(seed: int, episodes: int) -> str:
    """Digest the NumPy RNG recipe identifying DQN.evaluate's held-out stream."""
    if isinstance(seed, (bool, np.bool_)) or not isinstance(seed, (int, np.integer)) or int(seed) < 0:
        raise ValueError("evaluation seed must be a non-negative integer")
    if isinstance(episodes, (bool, np.bool_)) or not isinstance(episodes, (int, np.integer)) or int(episodes) < 1:
        raise ValueError("episodes must be a positive integer")
    # DQN.evaluate consumes one NumPy Generator stream directly (latent worlds,
    # then outcome draws); this manifest identifies that exact stream recipe.
    raw = json.dumps({"generator": "numpy.default_rng", "seed": int(seed),
                      "episodes": int(episodes), "evaluation": "BernoulliMetaDQN.evaluate"},
                     sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def run_exact_dp_decision_pipeline(*, context: ExecutionContext, alpha, beta,
                                   cost: float, horizon: int, max_states: int | None = None,
                                   evaluation_contract=None, evaluation_method_id: str | None = None,
                                   execution_stage: str = "development"):
    """Measure one exact finite-horizon DP solve with truthful native counters."""
    from .evaluation_entrypoint_guard_v721 import preflight_entrypoint
    preflight_entrypoint(evaluation_contract=evaluation_contract,
        evaluation_method_id=evaluation_method_id, execution_stage=execution_stage)
    context.validate()
    from .bmps import exact_meta_dp
    holder = {}

    def solve():
        holder["result"] = exact_meta_dp(alpha, beta, cost, horizon, max_states=max_states)
        return holder["result"]

    def measure(result):
        states = result.get("states")
        if isinstance(states, bool) or not isinstance(states, int) or states < 1:
            raise RuntimeError("exact DP did not report a valid memoized-state count")
        return PhaseMeasurement(
            counts={"dp_states_expanded": states, "inference_actions": 0},
            native_work_unit="exact_dp_memoized_states", native_work_count=states,
            notes="One exact solver call; memoized states are not environment episodes or policy decisions.",
        )

    outputs, assembled = run_comparator_pipeline(
        method_id="exact_dp_bernoulli_metalevel",
        context=context,
        phases=(PhaseCall("inference", solve, measure),),
        plan=PipelinePlan(
            required_phases=("inference",),
            required_resource_fields=("dp_states_expanded", "inference_actions",
                                      "end_to_end_wall_seconds", "native_work_unit", "native_work_count"),
            single_phase_count_fields=("dp_states_expanded", "inference_actions"),
        ),
        evaluation_contract=evaluation_contract, execution_stage=execution_stage,
    )
    return outputs[0], assembled


def run_dqn_lifecycle_pipeline(*, context: ExecutionContext, agent,
                               cost: float, train_steps: int,
                               test_episodes: int, evaluation_seed: int,
                               checkpoint_load_path=None, checkpoint_save_path=None,
                               evaluation_contract=None, evaluation_method_id: str | None = None,
                               execution_stage: str = "development"):
    """Run and measure one DQN training + held-out evaluation lifecycle.

    The agent must be initialized with context.algorithm_seed. The context's
    test manifest must hash the supplied evaluation seed and episode count.
    """
    from .evaluation_entrypoint_guard_v721 import preflight_entrypoint
    preflight_entrypoint(evaluation_contract=evaluation_contract,
        evaluation_method_id=evaluation_method_id, execution_stage=execution_stage)
    context.validate()
    if isinstance(agent.seed, (bool, np.bool_)) or int(agent.seed) != context.algorithm_seed:
        raise ValueError("DQN agent seed must match context.algorithm_seed")
    expected = seed_manifest_sha256(evaluation_seed, test_episodes)
    if context.test_seed_manifest_sha256 != expected:
        raise ValueError("context test seed manifest does not match DQN evaluation seed block")

    state = {"train": None, "test": None}
    phases = []

    if checkpoint_load_path is not None:
        def load_checkpoint():
            agent.load_checkpoint_file(checkpoint_load_path)
            return {"loaded": True, "path": str(checkpoint_load_path)}
        phases.append(PhaseCall("setup", load_checkpoint,
            lambda _r: PhaseMeasurement(notes="DQN checkpoint deserialization and restore included in setup lifecycle time.")))

    def train():
        state["train"] = agent.train(cost=cost, steps=train_steps)
        return state["train"]

    def measure_train(result):
        steps = result.get("steps_executed")
        episodes = result.get("episodes_completed")
        if isinstance(steps, bool) or not isinstance(steps, int) or steps < 1:
            raise RuntimeError("DQN training returned invalid environment-step count")
        if isinstance(episodes, bool) or not isinstance(episodes, int) or episodes < 0:
            raise RuntimeError("DQN training returned invalid completed-episode count")
        return PhaseMeasurement(
            counts={"training_env_steps": steps, "training_episodes": episodes},
            notes="Measured from the DQN agent's actual training return; variant settings are explicit.",
        )

    def evaluate():
        state["test"] = agent.evaluate(cost=cost, episodes=test_episodes, seed=evaluation_seed)
        return state["test"]

    def measure_test(result):
        computations = result.get("computations")
        if not isinstance(computations, list) or len(computations) != test_episodes:
            raise RuntimeError("DQN evaluation computation trace does not match requested episodes")
        if any(isinstance(x, bool) or not isinstance(x, (int, np.integer)) or x < 0
               or x > agent.config.horizon - 1 for x in computations):
            raise RuntimeError("DQN evaluation returned invalid computation counts")
        actions = int(sum(int(x) for x in computations)) + test_episodes
        return PhaseMeasurement(
            counts={"inference_actions": actions}, test_episodes=test_episodes,
            native_work_unit="dqn_inference_decisions", native_work_count=actions,
            notes="Held-out evaluation; inference decisions include computation actions and one STOP per episode.",
        )

    phases.extend((PhaseCall("training", train, measure_train),
                   PhaseCall("test", evaluate, measure_test)))

    if checkpoint_save_path is not None:
        def save_checkpoint():
            saved = agent.save_checkpoint(checkpoint_save_path)
            return {"saved": True, "path": str(saved)}
        phases.append(PhaseCall("logging", save_checkpoint,
            lambda _r: PhaseMeasurement(notes="DQN checkpoint serialization and durable file write included in logging lifecycle time.")))

    required_phases = tuple(x.name for x in phases)
    outputs, assembled = run_comparator_pipeline(
        method_id="dqn_bernoulli_metalevel_explicit_variant",
        context=context,
        phases=tuple(phases),
        plan=PipelinePlan(
            required_phases=required_phases,
            required_resource_fields=("training_env_steps", "training_episodes", "test_episodes",
                                      "inference_actions", "end_to_end_wall_seconds",
                                      "native_work_unit", "native_work_count"),
            single_phase_count_fields=("training_env_steps", "training_episodes", "test_episodes",
                                       "inference_actions"),
        ),
        evaluation_contract=evaluation_contract, execution_stage=execution_stage,
    )
    offset = 1 if checkpoint_load_path is not None else 0
    return {"training": outputs[offset], "evaluation": outputs[offset + 1],
            "checkpoint_loaded": checkpoint_load_path is not None,
            "checkpoint_saved": checkpoint_save_path is not None}, assembled
