"""End-to-end instrumented Bayesian bandit comparator episode (v6.82).

This adapter is a development integration of the canonical greedy, Thompson,
KG, IDS and V-IDS episode implementations. It preserves the random streams
and episode semantics of bandit_experiment.run_bandit_episode while exposing
separate setup, inference, environment, scoring and test-recording phases.

It is not a confirmatory benchmark launcher and must only be used with
explicitly authorized development contexts until research gates are cleared.
"""
from __future__ import annotations

import hashlib
from typing import Any

import numpy as np

from .bandit_baselines import select_action
from .bandit_experiment import _u
from .baseline_instrumentation_v668 import ExecutionContext, canonical_fingerprint
from .comparator_pipeline_v680 import (
    PhaseCall, PhaseMeasurement, PipelinePlan, run_comparator_pipeline,
)


SUPPORTED_METHODS = ("greedy", "thompson", "kg", "ids", "vids")


def _native_work(method: str, arms: int, ids_samples: int) -> tuple[str, int]:
    if method in {"ids", "vids"}:
        return "ids_posterior_arm_draws", ids_samples * arms
    if method == "thompson":
        return "thompson_posterior_arm_draws", arms
    if method == "kg":
        return "kg_exact_arm_evaluations", arms
    if method == "greedy":
        return "greedy_posterior_mean_arm_evaluations", arms
    raise ValueError(f"unsupported bandit method: {method}")


def make_bandit_execution_context(
    *, seed: int, arms: int, horizon: int, prior: tuple[float, float],
    budget_mode: str = "equal_simulation",
) -> ExecutionContext:
    """Create explicit development provenance for one bandit episode."""
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if not isinstance(arms, int) or isinstance(arms, bool) or arms < 2:
        raise ValueError("arms must be an integer >= 2")
    if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon < 1:
        raise ValueError("horizon must be a positive integer")
    if len(prior) != 2 or any(not np.isfinite(x) or x <= 0 for x in prior):
        raise ValueError("prior must contain two finite positive values")
    seed_manifest = {"kind": "development_episode_seed", "seeds": [seed]}
    # Bind the context to the realized latent evaluation world, not merely
    # the generator configuration. The planner never receives this vector.
    realized_theta = np.random.default_rng(seed).beta(
        prior[0], prior[1], size=arms
    )
    world_manifest = {
        "kind": "beta_bernoulli_bandit_realized_world",
        "seed": seed, "arms": arms, "horizon": horizon,
        "prior": [float(prior[0]), float(prior[1])],
        "theta": [float(x) for x in realized_theta],
        "environment_reward_stream": "blake2b(seed,t,arm)",
    }
    return ExecutionContext(
        condition_id=f"bandit_arms{arms}_h{horizon}_prior{prior[0]}_{prior[1]}",
        budget_mode=budget_mode,
        test_seed_block="development_only_single_episode",
        test_seed_manifest_sha256=canonical_fingerprint(seed_manifest),
        evaluation_world_manifest_sha256=canonical_fingerprint(world_manifest),
        hardware_fingerprint=canonical_fingerprint({
            "platform": __import__("platform").platform(),
            "machine": __import__("platform").machine(),
            "processor": __import__("platform").processor(),
        }),
        software_fingerprint=canonical_fingerprint({
            "python": __import__("platform").python_version(),
            "numpy": np.__version__,
            "adapter": "aether_v6.bandit_pipeline_v681_v682",
        }),
        algorithm_seed=seed,
    ).validate()


def run_bandit_comparator_episode(
    seed: int, method: str, *, arms: int = 5, horizon: int = 50,
    prior: tuple[float, float] = (2.0, 2.0), ids_samples: int = 3000,
    context: ExecutionContext | None = None, evaluation_contract=None,
    evaluation_method_id: str | None = None, execution_stage: str = "development",
) -> tuple[dict[str, Any], Any]:
    """Run one real bandit comparator episode through the canonical runner.

    Returned record has separate phase durations and full end-to-end timing.
    The native work unit is method-specific; it must not be compared as a
    common scalar across different methods.
    """
    from .evaluation_entrypoint_guard_v721 import preflight_entrypoint
    preflight_entrypoint(evaluation_contract=evaluation_contract,
        evaluation_method_id=evaluation_method_id, execution_stage=execution_stage)
    if method not in SUPPORTED_METHODS:
        raise ValueError(f"method must be one of {SUPPORTED_METHODS}")
    if isinstance(ids_samples, bool) or not isinstance(ids_samples, int) or ids_samples < 2:
        raise ValueError("ids_samples must be an integer >= 2")
    if context is None:
        context = make_bandit_execution_context(
            seed=seed, arms=arms, horizon=horizon, prior=prior
        )
    if context.algorithm_seed != seed:
        raise ValueError("context algorithm_seed must match episode seed")
    context.validate()

    unit, _ = _native_work(method, arms, ids_samples)
    state: dict[str, Any] = {
        "theta": None, "alpha": None, "beta": None,
        "policy_rng": None, "choices": [], "rewards": [],
        "regret": 0.0, "reward": 0.0, "pending_action": None,
        "result": None,
    }

    def metric(*, counts=None, episodes=None, native=False, notes=""):
        payload = {"inference_actions": 0}
        payload.update(counts or {})
        return PhaseMeasurement(
            counts=payload,
            test_episodes=episodes,
            native_work_unit=unit if native else None,
            native_work_count=_native_work(method, arms, ids_samples)[1] * horizon
            if native else None,
            notes=notes,
        )

    phases: list[PhaseCall] = []

    def setup():
        root = np.random.default_rng(seed)
        state["theta"] = root.beta(prior[0], prior[1], size=arms)
        state["alpha"] = np.full(arms, prior[0], dtype=float)
        state["beta"] = np.full(arms, prior[1], dtype=float)
        state["policy_rng"] = np.random.default_rng(seed ^ 0xBADC0DE)
        return {"arms": arms, "horizon": horizon}

    phases.append(PhaseCall(
        "setup", setup,
        lambda _r: metric(notes="Initialized latent world and posterior state."),
    ))

    for t in range(horizon):
        def infer(t=t):
            action = select_action(
                method, state["alpha"], state["beta"],
                rng=state["policy_rng"], ids_samples=ids_samples,
                seed=(seed + t * 104729) & 0xffffffff,
            )
            state["pending_action"] = int(action)
            state["choices"].append(int(action))
            return int(action)

        def infer_measure(_r, t=t):
            draws_per_decision = (
                ids_samples * arms if method in {"ids", "vids"}
                else arms if method == "thompson" else 0
            )
            # The episode-total native count is attached once, to the first
            # inference phase. This avoids pretending zero native work was
            # measured in unrelated setup/environment/scoring phases.
            decision_counts = {"inference_actions": 1}
            if t == 0:
                decision_counts["posterior_mc_draws"] = draws_per_decision * horizon
            return metric(
                counts=decision_counts,
                native=(t == 0),
                notes=f"{method} decision {t + 1}/{horizon}; native episode total is attributed once.",
            )

        phases.append(PhaseCall("inference", infer, infer_measure))

        def environment(t=t):
            action = state["pending_action"]
            reward = int(_u(seed, t, action) < state["theta"][action])
            state["alpha"][action] += reward
            state["beta"][action] += 1 - reward
            state["rewards"].append(reward)
            state["regret"] += float(state["theta"].max() - state["theta"][action])
            state["reward"] += reward
            return reward

        phases.append(PhaseCall(
            "environment", environment,
            lambda _r, t=t: metric(notes=f"One common-random-number Bernoulli outcome at step {t + 1}."),
        ))

    def scoring():
        state["result"] = {
            "seed": int(seed), "method": method,
            "regret": float(state["regret"]), "reward": int(state["reward"]),
            "choices": list(state["choices"]),
        }
        return state["result"]

    phases.append(PhaseCall(
        "scoring", scoring,
        lambda _r: metric(notes="Computed cumulative pseudo-regret and realized reward."),
    ))

    def test_record():
        # This phase records the completed evaluation unit; it does not
        # re-run the policy or consume another random number.
        return dict(state["result"])

    phases.append(PhaseCall(
        "test", test_record,
        lambda _r: metric(episodes=1, notes="One completed development evaluation episode."),
    ))

    plan = PipelinePlan(
        required_phases=("setup", "inference", "environment", "scoring", "test"),
        additive_count_fields=("inference_actions",),
        single_phase_count_fields=("test_episodes", "posterior_mc_draws", "native_work_count"),
        required_resource_fields=(
            "test_episodes", "end_to_end_wall_seconds",
            "native_work_unit", "native_work_count",
        ),
    )
    outputs, assembled = run_comparator_pipeline(
        method_id=f"bandit_{method}", context=context, phases=phases, plan=plan,
        evaluation_contract=evaluation_contract, execution_stage=execution_stage,
    )
    # Exact semantic equivalence with the legacy episode is checked by tests.
    return dict(state["result"]), assembled
