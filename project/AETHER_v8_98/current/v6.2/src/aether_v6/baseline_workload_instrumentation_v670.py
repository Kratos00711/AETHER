"""Native-work-unit adapters for VOC, BAMCP and finite-horizon UCT.

The adapters intentionally retain distinct units: VOC computations, BAMCP/UCT
search simulations and expanded nodes. They do not equate these unlike units.
"""
from __future__ import annotations
import time
from dataclasses import replace
from .baseline_instrumentation_v668 import ExecutionContext
from .bmps_resource_accounting_v664 import ResourceRecord


def _base_record(method_id, context, wall, cpu, *, notes):
    context.validate()
    return ResourceRecord(
        method_id=method_id, condition_id=context.condition_id,
        budget_mode=context.budget_mode, test_seed_block=context.test_seed_block,
        test_seed_manifest_sha256=context.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
        hardware_fingerprint=context.hardware_fingerprint,
        software_fingerprint=context.software_fingerprint,
        inference_seconds=wall, end_to_end_wall_seconds=wall, cpu_seconds=cpu,
        algorithm_seed=context.algorithm_seed, notes=notes)


def measure_voc_run(tree, budget, *, context: ExecutionContext, kind="static",
                    samples=12000, seed=None, stop_rule="fixed", score_backend="mc"):
    """Measure one static/dynamic VOC policy run; count returned computations."""
    if seed is None: seed=context.algorithm_seed
    wall0=time.perf_counter(); cpu0=time.process_time()
    result=tree.run(budget,kind=kind,samples=samples,seed=seed,
                    stop_rule=stop_rule,score_backend=score_backend)
    wall=time.perf_counter()-wall0; cpu=time.process_time()-cpu0
    record=_base_record(f"voc_{kind}",context,wall,cpu,
        notes="VOC native unit is selected leaf computations; posterior MC draw total is not reported because nested estimator calls are not instrumented at draw level.")
    computations=int(result["computations_used"])
    return result,replace(record,inference_actions=computations,
                           native_work_unit="voc_leaf_computations",
                           native_work_count=computations,
                           test_episodes=None).validate()


def measure_bamcp_search(spec, counts, invested, remaining, *, context: ExecutionContext,
                         simulations: int, exploration: float=1.4):
    """Measure BAMCP and report its own simulations and expanded tree nodes."""
    from .bamcp import bamcp_search
    wall0=time.perf_counter(); cpu0=time.process_time()
    action,diag=bamcp_search(spec,counts,invested,remaining,simulations=simulations,
                             seed=context.algorithm_seed,exploration=exploration)
    wall=time.perf_counter()-wall0; cpu=time.process_time()-cpu0
    record=_base_record("bamcp_root_sampled_uct",context,wall,cpu,
        notes="search_simulations counts root-sampled BAMCP simulations; search_nodes_expanded counts diagnostics.expanded_nodes. Neither is scalarized as environment actions.")
    return (action,diag),replace(record,search_simulations=int(simulations),
        search_nodes_expanded=int(diag["expanded_nodes"]),
        native_work_unit="bamcp_root_simulations",native_work_count=int(simulations),
        test_episodes=None).validate()


def measure_uct_search(mdp, root_state, horizon, *, context: ExecutionContext,
                       simulations: int=1000, exploration=2**0.5, gamma=1.0):
    """Measure finite-horizon UCT with native simulation/node counters."""
    from .uct_mcts import run_uct
    wall0=time.perf_counter(); cpu0=time.process_time()
    result=run_uct(mdp,root_state,horizon,simulations=simulations,
                   exploration=exploration,gamma=gamma,seed=context.algorithm_seed)
    wall=time.perf_counter()-wall0; cpu=time.process_time()-cpu0
    record=_base_record("finite_horizon_uct",context,wall,cpu,
        notes="search_simulations and search_nodes_expanded are native UCT diagnostics; not directly interchangeable with VOC computations or BAMCP transitions.")
    return result,replace(record,search_simulations=int(result.simulations),
        search_nodes_expanded=int(result.expanded_nodes),
        native_work_unit="finite_horizon_uct_simulations",
        native_work_count=int(result.simulations),test_episodes=None).validate()
