"""Instrumentation for BMPS BO tuning and budget-separated protocol calls.

This module measures actual objective/episode calls and posterior feature work.
The current BMPS implementations resolve episode runners through module globals;
we wrap those globals under a process-local lock and always restore them. Do not
run instrumented tuning concurrently with uninstrumented BMPS calls in threads.
"""
from __future__ import annotations
from dataclasses import replace
from threading import RLock
import time
import numpy as np

from .baseline_instrumentation_v668 import ExecutionContext
from .bmps_resource_accounting_v664 import ResourceRecord

_PATCH_LOCK=RLock()


def _counter_wrapper(original, *, arms: int, mc_samples: int, counters: dict):
    def wrapped(*args, **kwargs):
        out=original(*args,**kwargs)
        if not isinstance(out,tuple) or len(out)<2:
            raise RuntimeError("BMPS episode runner returned an unexpected result shape")
        raw_computations=out[1]
        if isinstance(raw_computations,(bool,np.bool_)) or not isinstance(raw_computations,(int,np.integer)):
            raise RuntimeError("BMPS computation count must be an integer")
        computations=int(raw_computations)
        if computations<0:
            raise RuntimeError("BMPS computation count cannot be negative")
        decisions=computations+1  # terminal STOP decision is included
        counters["episodes"]+=1
        counters["computations"]+=computations
        counters["decisions"]+=decisions
        counters["posterior_mc_draws"]+=decisions*mc_samples*arms
        return out
    return wrapped


def measure_bmps_bo_tuning(dev_seeds, *, context: ExecutionContext, arms=3,
                           horizon=25, cost=.02, iterations=30, mc_samples=3000,
                           seed: int | None=None):
    """Measure the GP-BO tuning function, including objective episodes.

    `gp_objective_evaluations` is the number of evaluated weight vectors;
    `candidate_validation_episodes` is objective vectors × development seeds.
    This is tuning workload, not held-out test evaluation.
    """
    context.validate()
    if seed is None: seed=context.algorithm_seed
    if isinstance(seed,bool) or not isinstance(seed,(int,np.integer)) or int(seed)!=context.algorithm_seed:
        raise ValueError("BO seed must match context.algorithm_seed")
    seeds=[int(x) for x in dev_seeds]
    if not seeds or any(x<0 for x in seeds):
        raise ValueError("dev_seeds must be a non-empty sequence of non-negative integers")
    if isinstance(arms,bool) or not isinstance(arms,int) or arms<2:
        raise ValueError("arms must be an integer >= 2")
    if isinstance(mc_samples,bool) or not isinstance(mc_samples,int) or mc_samples<2:
        raise ValueError("mc_samples must be an integer >= 2")
    from . import bmps
    counters={"episodes":0,"computations":0,"decisions":0,"posterior_mc_draws":0}
    with _PATCH_LOCK:
        original=bmps.run_bmps_multi_episode
        bmps.run_bmps_multi_episode=_counter_wrapper(original,arms=arms,mc_samples=mc_samples,counters=counters)
        wall0=time.perf_counter(); cpu0=time.process_time()
        try:
            result=bmps.tune_bmps_multi_bo(seeds,arms=arms,horizon=horizon,cost=cost,
                                            iterations=iterations,seed=int(seed),mc_samples=mc_samples)
        finally:
            wall=time.perf_counter()-wall0; cpu=time.process_time()-cpu0
            bmps.run_bmps_multi_episode=original
    objective_evals=int(result["trials"])
    if counters["episodes"] != objective_evals*len(seeds):
        raise RuntimeError("observed BMPS episode calls do not match BO objective-evaluation accounting")
    record=ResourceRecord(
        method_id="bmps_gp_bo_tuning",condition_id=context.condition_id,
        budget_mode=context.budget_mode,test_seed_block=context.test_seed_block,
        test_seed_manifest_sha256=context.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
        hardware_fingerprint=context.hardware_fingerprint,
        software_fingerprint=context.software_fingerprint,
        candidate_validation_episodes=counters["episodes"],
        posterior_mc_draws=counters["posterior_mc_draws"],
        gp_objective_evaluations=objective_evals,
        inference_actions=counters["decisions"],
        native_work_unit="bmps_posterior_arm_draws",
        native_work_count=counters["posterior_mc_draws"],
        tuning_seconds=wall,end_to_end_wall_seconds=wall,cpu_seconds=cpu,
        algorithm_seed=int(seed),
        notes=("Development tuning workload. Objective evaluations count evaluated weight vectors; "
               "candidate_validation_episodes counts all development episodes across vectors. "
               "No held-out test episodes are included; GP settings remain an implementation variant."))
    return result,record.validate()


def measure_bmps_budget_protocol(*, context: ExecutionContext, **protocol_kwargs):
    """Measure separated BO-training, shortlist-validation and test phases.

    Phase assignment follows the protocol's call order: BO iterations, top-k
    shortlist evaluations, then one final test evaluation. Source ambiguity in
    the 5,000-episode shortlist budget is retained as a caller-selected variant.
    """
    context.validate()
    from . import bmps_protocol as protocol
    if "arms" not in protocol_kwargs or "seed" not in protocol_kwargs:
        raise ValueError("arms and seed are required for auditable BMPS protocol measurement")
    # Do not normalize/cast caller inputs before the protocol validates them:
    # int(True), int(2.5), etc. would otherwise silently alter the declared design.
    seed=protocol_kwargs["seed"]
    if isinstance(seed,(bool,np.bool_)) or not isinstance(seed,(int,np.integer)) or int(seed)<0:
        raise ValueError("protocol seed must be a non-negative integer")
    if int(seed)!=context.algorithm_seed:
        raise ValueError("protocol seed must match context.algorithm_seed")
    arms=protocol_kwargs["arms"]
    mc_samples=protocol_kwargs.get("mc_samples",3000)
    bo_iterations=protocol_kwargs.get("bo_iterations",10)
    top_k=protocol_kwargs.get("selection_top_k",5)
    selection_mode=protocol_kwargs.get("selection_budget_mode","per_candidate")
    selection_input=protocol_kwargs.get("selection_episodes",5000)
    for name,value in (("arms",arms),("mc_samples",mc_samples),("bo_iterations",bo_iterations),
                       ("selection_top_k",top_k),("selection_episodes",selection_input)):
        if isinstance(value,(bool,np.bool_)) or not isinstance(value,(int,np.integer)) or int(value)<1:
            raise ValueError(f"{name} must be a positive integer")
    if selection_mode not in {"per_candidate","pooled_total"}:
        raise ValueError("selection_budget_mode must be per_candidate or pooled_total")
    if top_k>bo_iterations:
        raise ValueError("selection_top_k cannot exceed bo_iterations")
    if selection_mode=="pooled_total" and (selection_input<top_k or selection_input%top_k):
        raise ValueError("pooled_total selection_episodes must be >= top_k and divisible by top_k")
    selection_per=selection_input//top_k if selection_mode=="pooled_total" else selection_input
    expected_calls=bo_iterations+top_k+1
    counters={"episodes":0,"computations":0,"decisions":0,"posterior_mc_draws":0}
    phase_times={"training":0.0,"validation":0.0,"test":0.0}
    call_index={"n":0}
    with _PATCH_LOCK:
        original_runner=protocol.run_bmps_multi_episode
        original_evaluate=protocol._evaluate
        protocol.run_bmps_multi_episode=_counter_wrapper(original_runner,arms=arms,mc_samples=mc_samples,counters=counters)
        def timed_evaluate(*args,**kwargs):
            idx=call_index["n"]; call_index["n"]+=1
            t0=time.perf_counter()
            try: return original_evaluate(*args,**kwargs)
            finally:
                elapsed=time.perf_counter()-t0
                phase="training" if idx<bo_iterations else ("validation" if idx<bo_iterations+top_k else "test")
                phase_times[phase]+=elapsed
        protocol._evaluate=timed_evaluate
        wall0=time.perf_counter(); cpu0=time.process_time()
        try:
            result=protocol.run_bmps_multi_paper_protocol(**protocol_kwargs)
        finally:
            wall=time.perf_counter()-wall0; cpu=time.process_time()-cpu0
            protocol.run_bmps_multi_episode=original_runner
            protocol._evaluate=original_evaluate
    if call_index["n"] != expected_calls:
        raise RuntimeError(f"expected {expected_calls} phase evaluation calls, observed {call_index['n']}")
    # The held-out seed manifest is part of ExecutionContext provenance. Verify
    # it against the exact deterministic test stream generated by the protocol.
    root=np.random.SeedSequence(int(seed))
    test_rng=np.random.default_rng(root.spawn(4)[3])
    expected_test_seeds=[int(x) for x in test_rng.integers(0,2**32,
                         size=int(protocol_kwargs.get("test_episodes",2000)),dtype=np.uint32)]
    import hashlib, json
    expected_test_hash=hashlib.sha256(json.dumps(expected_test_seeds,separators=(",",":" )).encode("utf-8")).hexdigest()
    if context.test_seed_manifest_sha256 != expected_test_hash:
        raise ValueError("context.test_seed_manifest_sha256 does not match protocol held-out test seed manifest")
    expected_episodes=(bo_iterations*int(protocol_kwargs.get("train_episodes",1000))+
                       top_k*selection_per+int(protocol_kwargs.get("test_episodes",2000)))
    if counters["episodes"] != expected_episodes:
        raise RuntimeError("observed episode count does not match declared separated protocol budgets")
    # Residual orchestration includes BO proposal/GP fitting plus ranking,
    # protocol bookkeeping and seed generation; it is not a pure GP timer.
    tuning=max(0.0,wall-sum(phase_times.values()))
    # The protocol record describes one complete panel, including held-out test episodes.
    record=ResourceRecord(
        method_id="bmps_multi_budget_protocol",condition_id=context.condition_id,
        budget_mode=context.budget_mode,test_seed_block=context.test_seed_block,
        test_seed_manifest_sha256=context.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
        hardware_fingerprint=context.hardware_fingerprint,
        software_fingerprint=context.software_fingerprint,
        training_episodes=bo_iterations*int(protocol_kwargs.get("train_episodes",1000)),
        candidate_validation_episodes=top_k*selection_per,
        test_episodes=int(protocol_kwargs.get("test_episodes",2000)),
        posterior_mc_draws=counters["posterior_mc_draws"],
        gp_objective_evaluations=bo_iterations,
        inference_actions=counters["decisions"],
        native_work_unit="bmps_posterior_arm_draws",
        native_work_count=counters["posterior_mc_draws"],
        training_seconds=phase_times["training"],
        validation_seconds=phase_times["validation"],
        test_seconds=phase_times["test"],
        tuning_seconds=tuning,end_to_end_wall_seconds=wall,cpu_seconds=cpu,
        algorithm_seed=context.algorithm_seed,
        notes=("Measured budget-separated BMPS protocol. tuning_seconds is the residual "
               "orchestration interval (GP proposal/fitting plus ranking, seed generation and bookkeeping), "
               "not a pure GP timer. "
               "Shortlist validation and held-out test wall times are retained separately. "
               "Validation/test episodes are not pooled into training. Inspect result.classification; "
               "this measurement does not certify author-code fidelity or confirmatory status."))
    return result,record.validate()
