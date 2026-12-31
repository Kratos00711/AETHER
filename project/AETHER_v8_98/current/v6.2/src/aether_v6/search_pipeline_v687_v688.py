"""Canonical BAMCP and finite-horizon UCT search-call pipelines (v6.88).

These adapters measure a planner invocation, not a completed environment
episode. Evaluation episodes and realized rewards must be measured by the
separate evaluation harness.
"""
from __future__ import annotations

from dataclasses import asdict, is_dataclass
from typing import Any, Mapping
import platform
import numpy as np

from .baseline_instrumentation_v668 import ExecutionContext, canonical_fingerprint
from .comparator_pipeline_v680 import (
    PhaseCall, PhaseMeasurement, PipelinePlan, run_comparator_pipeline,
)




def _jsonable(value: Any):
    """Convert common structured states to deterministic JSON-compatible data."""
    if is_dataclass(value):
        return _jsonable(asdict(value))
    if isinstance(value, Mapping):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_jsonable(v) for v in value]
    if isinstance(value, np.generic):
        return value.item()
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise ValueError(
        "root_state must be JSON-compatible or represented explicitly in a stable manifest"
    )


def _stable_manifest(value: Any, *, supplied: Mapping[str, Any] | None = None):
    if supplied is not None:
        if not isinstance(supplied, Mapping):
            raise ValueError("world_manifest must be a mapping")
        return dict(supplied)
    if is_dataclass(value):
        return asdict(value)
    raise ValueError(
        "a serializable dataclass environment or explicit world_manifest is required "
        "for reproducible world provenance"
    )


def make_search_execution_context(
    *, seed: int, method_id: str, world_manifest: Mapping[str, Any],
    search_config: Mapping[str, Any], budget_mode: str = "equal_simulation",
) -> ExecutionContext:
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if method_id not in ("bamcp_root_sampled_uct", "finite_horizon_uct"):
        raise ValueError("unsupported search method_id")
    seed_manifest = {"kind": "development_search_seed", "seeds": [seed]}
    world_payload = {
        "environment": dict(world_manifest),
        "method_id": method_id,
        "search_config": dict(search_config),
    }
    return ExecutionContext(
        condition_id=f"{method_id}_{canonical_fingerprint(world_payload)[:12]}",
        budget_mode=budget_mode,
        test_seed_block="development_only_single_search_call",
        test_seed_manifest_sha256=canonical_fingerprint(seed_manifest),
        evaluation_world_manifest_sha256=canonical_fingerprint(world_payload),
        hardware_fingerprint=canonical_fingerprint({
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        }),
        software_fingerprint=canonical_fingerprint({
            "python": platform.python_version(),
            "numpy": np.__version__,
            "adapter": "aether_v6.search_pipeline_v687_v688",
        }),
        algorithm_seed=seed,
    ).validate()


def _run_search_pipeline(
    *, method_id: str, context: ExecutionContext, call,
    search_simulations: int, output_builder, evaluation_contract=None,
    execution_stage: str = "development",
):
    state = {"output": None, "validated": False}

    def setup():
        state["validated"] = True
        return {"ready": True}

    def infer():
        if not state["validated"]:
            raise RuntimeError("search pipeline setup did not complete")
        state["output"] = call()
        return state["output"]

    def measure_inference(output):
        if method_id == "finite_horizon_uct":
            sims = int(output.simulations)
            nodes = int(output.expanded_nodes)
            unit = "finite_horizon_uct_simulations"
        else:
            _action, diagnostics = output
            sims = int(search_simulations)
            nodes = int(diagnostics["expanded_nodes"])
            unit = "bamcp_root_simulations"
        if sims != int(search_simulations):
            raise RuntimeError("planner-reported simulation count differs from requested budget")
        if nodes < 0:
            raise RuntimeError("planner reported a negative expanded-node count")
        return PhaseMeasurement(
            counts={
                "search_simulations": sims,
                "search_nodes_expanded": nodes,
            },
            native_work_unit=unit,
            native_work_count=sims,
            notes=(
                "Planner search-call accounting only; no environment episode or "
                "realized test reward is implied."
            ),
        )

    def score():
        state["output"] = output_builder(state["output"])
        return state["output"]

    phases = (
        PhaseCall("setup", setup),
        PhaseCall("inference", infer, measure_inference),
        PhaseCall("scoring", score),
    )
    plan = PipelinePlan(
        required_phases=("setup", "inference", "scoring"),
        single_phase_count_fields=(
            "search_simulations", "search_nodes_expanded", "native_work_count",
        ),
        required_resource_fields=(
            "end_to_end_wall_seconds", "search_simulations",
            "search_nodes_expanded", "native_work_unit", "native_work_count",
        ),
    )
    outputs, assembled = run_comparator_pipeline(
        method_id=method_id, context=context, phases=phases, plan=plan,
        evaluation_contract=evaluation_contract, execution_stage=execution_stage,
    )
    if assembled.record.native_work_count != assembled.record.search_simulations:
        raise RuntimeError("native search count does not match search_simulations")
    return outputs[-1], assembled


def run_bamcp_search_pipeline(
    spec, root_state, remaining: int, *,
    simulations: int, seed: int, exploration: float = 1.4,
    variant: str = "arena", context: ExecutionContext | None = None,
    world_manifest: Mapping[str, Any] | None = None, evaluation_contract=None,
    evaluation_method_id: str | None = None, execution_stage: str = "development",
):
    """Measure one root-sampled BAMCP search in Arena or delayed Chain Arena."""
    from .evaluation_entrypoint_guard_v721 import preflight_entrypoint
    preflight_entrypoint(evaluation_contract=evaluation_contract,
        evaluation_method_id=evaluation_method_id, execution_stage=execution_stage)
    if isinstance(simulations, bool) or not isinstance(simulations, int) or simulations < 1:
        raise ValueError("simulations must be a positive integer")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if variant not in ("arena", "chain"):
        raise ValueError("variant must be 'arena' or 'chain'")
    if context is None:
        manifest = _stable_manifest(spec, supplied=world_manifest)
        context = make_search_execution_context(
            seed=seed, method_id="bamcp_root_sampled_uct",
            world_manifest=manifest,
            search_config={
                "variant": variant, "root_state": _jsonable(root_state),
                "remaining": remaining, "simulations": simulations,
                "exploration": float(exploration),
            },
        )
    if context.algorithm_seed != seed:
        raise ValueError("context algorithm_seed must match search seed")
    context.validate()

    if variant == "arena":
        from .bamcp import bamcp_search
        if not isinstance(root_state, (tuple, list)) or len(root_state) != 2:
            raise ValueError("Arena BAMCP root_state must be (counts, invested_mask)")
        counts, invested = root_state
        call = lambda: bamcp_search(
            spec, counts, invested, remaining,
            simulations=simulations, seed=seed, exploration=exploration,
        )
        builder = lambda out: {"action": out[0], "diagnostics": out[1]}
    else:
        from .bamcp_chain import bamcp_chain_search
        state = root_state
        call = lambda: bamcp_chain_search(
            spec, state, remaining,
            simulations=simulations, seed=seed, exploration=exploration,
        )
        builder = lambda out: {"action": out[0], "diagnostics": out[1]}
    return _run_search_pipeline(
        method_id="bamcp_root_sampled_uct", context=context, call=call,
        search_simulations=simulations, output_builder=builder,
        evaluation_contract=evaluation_contract, execution_stage=execution_stage,
    )


def run_uct_search_pipeline(
    mdp, root_state, horizon: int, *,
    simulations: int = 1000, exploration: float = 2 ** 0.5,
    gamma: float = 1.0, seed: int = 0,
    context: ExecutionContext | None = None,
    world_manifest: Mapping[str, Any] | None = None, evaluation_contract=None,
    evaluation_method_id: str | None = None, execution_stage: str = "development",
):
    """Measure one generic finite-horizon UCT search invocation."""
    from .evaluation_entrypoint_guard_v721 import preflight_entrypoint
    preflight_entrypoint(evaluation_contract=evaluation_contract,
        evaluation_method_id=evaluation_method_id, execution_stage=execution_stage)
    if isinstance(simulations, bool) or not isinstance(simulations, int) or simulations < 1:
        raise ValueError("simulations must be a positive integer")
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 0:
        raise ValueError("horizon must be a nonnegative integer")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if context is None:
        if world_manifest is None:
            raise ValueError(
                "generic MDP calls require an explicit world_manifest for provenance"
            )
        context = make_search_execution_context(
            seed=seed, method_id="finite_horizon_uct",
            world_manifest=world_manifest,
            search_config={
                "root_state": _jsonable(root_state), "horizon": horizon,
                "simulations": simulations, "exploration": float(exploration),
                "gamma": float(gamma),
            },
        )
    if context.algorithm_seed != seed:
        raise ValueError("context algorithm_seed must match search seed")
    context.validate()

    from .uct_mcts import run_uct
    call = lambda: run_uct(
        mdp, root_state, horizon, simulations=simulations,
        exploration=exploration, gamma=gamma, seed=seed,
    )
    return _run_search_pipeline(
        method_id="finite_horizon_uct", context=context, call=call,
        search_simulations=simulations,
        output_builder=lambda result: result,
        evaluation_contract=evaluation_contract, execution_stage=execution_stage,
    )
