"""Execution instrumentation adapters for development comparator audits.

These adapters collect method-specific work counters plus elapsed wall/CPU time.
They do not establish scientific resource equivalence: callers must provide
identical condition/seed/world identities and hardware/software fingerprints.
Peak RSS is intentionally left missing unless measured in an isolated process.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable
import hashlib
import json
import platform
import time
import numpy as np

from .bmps_resource_accounting_v664 import ResourceRecord


@dataclass(frozen=True)
class ExecutionContext:
    condition_id: str
    budget_mode: str
    test_seed_block: str
    test_seed_manifest_sha256: str
    evaluation_world_manifest_sha256: str
    hardware_fingerprint: str
    software_fingerprint: str
    algorithm_seed: int = 0
    wallclock_measurement_method: str | None = None

    def validate(self) -> "ExecutionContext":
        for name in ("condition_id", "budget_mode", "test_seed_block",
                     "hardware_fingerprint", "software_fingerprint"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name).strip():
                raise ValueError(f"{name} must be a non-empty string")
        for name in ("test_seed_manifest_sha256", "evaluation_world_manifest_sha256"):
            value=getattr(self,name)
            if not isinstance(value,str) or len(value)!=64 or any(c not in "0123456789abcdef" for c in value):
                raise ValueError(f"{name} must be a lowercase SHA-256 digest")
        if isinstance(self.algorithm_seed,bool) or not isinstance(self.algorithm_seed,int) or self.algorithm_seed<0:
            raise ValueError("algorithm_seed must be a non-negative integer")
        if self.budget_mode not in {"equal_simulation","equal_wallclock","joint_cap"}:
            raise ValueError("unsupported budget_mode")
        if self.wallclock_measurement_method is not None and (
            not isinstance(self.wallclock_measurement_method, str)
            or not self.wallclock_measurement_method.strip()
        ):
            raise ValueError("wallclock_measurement_method must be a non-empty string or None")
        if self.budget_mode == "equal_wallclock" and self.wallclock_measurement_method is None:
            # Legacy contexts remain valid for non-contract-bound paths. Contract-bound
            # audits below require the explicit measurement method.
            pass
        return self


def canonical_fingerprint(payload: dict[str, Any]) -> str:
    """Hash a caller-supplied, serializable environment/seed manifest."""
    raw=json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def _record(method_id: str, context: ExecutionContext, call: Callable[[], Any], *,
            phase: str,
            count_updates: dict[str,int] | None=None, test_episodes: int | None=1,
            notes: str="") -> tuple[Any,ResourceRecord]:
    context.validate()
    if test_episodes is not None and (isinstance(test_episodes,bool) or not isinstance(test_episodes,int) or test_episodes<1):
        raise ValueError("test_episodes must be a positive integer or None for non-evaluation calls")
    phase_fields = {
        "setup": "setup_seconds", "training": "training_seconds",
        "tuning": "tuning_seconds", "inference": "inference_seconds",
        "environment": "environment_seconds", "scoring": "scoring_seconds",
        "validation": "validation_seconds", "test": "test_seconds",
        "logging": "logging_seconds",
    }
    if phase not in phase_fields:
        raise ValueError(f"unsupported resource phase: {phase}")
    cpu0=time.process_time(); wall0=time.perf_counter()
    result=call()
    wall=time.perf_counter()-wall0; cpu=time.process_time()-cpu0
    counts=count_updates or {}
    record=ResourceRecord(
        method_id=method_id, condition_id=context.condition_id,
        budget_mode=context.budget_mode, test_seed_block=context.test_seed_block,
        test_seed_manifest_sha256=context.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
        hardware_fingerprint=context.hardware_fingerprint,
        software_fingerprint=context.software_fingerprint,
        test_episodes=test_episodes,
        posterior_mc_draws=counts.get("posterior_mc_draws"),
        gp_objective_evaluations=counts.get("gp_objective_evaluations"),
        dp_states_expanded=counts.get("dp_states_expanded"),
        inference_actions=counts.get("inference_actions"),
        training_env_steps=counts.get("training_env_steps"),
        training_episodes=counts.get("training_episodes"),
        candidate_validation_episodes=counts.get("candidate_validation_episodes"),
        **{phase_fields[phase]: wall}, end_to_end_wall_seconds=wall,
        cpu_seconds=cpu,
        # Deliberately not populated from process-lifetime ru_maxrss: that is
        # not an isolated per-method peak and would mislead parity comparisons.
        peak_rss_bytes=None, peak_gpu_memory_bytes=None,
        algorithm_seed=context.algorithm_seed,
        wallclock_measurement_method=context.wallclock_measurement_method,
        notes=notes,
    ).validate()
    return result,record


def measure_bandit_decision(method: str, alpha, beta, *, context: ExecutionContext,
                            ids_samples: int=50000):
    """Measure one IDS/V-IDS/KG/Thompson/greedy decision.

    IDS/V-IDS consume ids_samples posterior draws; Thompson consumes one draw
    per arm. These are scalar arm-level Beta variates, not environment steps.
    """
    from .bandit_baselines import select_action
    k=len(np.asarray(alpha))
    if method in {"ids","vids"}:
        draws=ids_samples*k
        native_unit="ids_posterior_arm_draws"
        native_count=draws
    elif method=="thompson":
        draws=k
        native_unit="thompson_posterior_arm_draws"
        native_count=k
    elif method=="kg":
        draws=0
        native_unit="kg_exact_arm_evaluations"
        native_count=k
    elif method=="greedy":
        draws=0
        native_unit="greedy_posterior_mean_arm_evaluations"
        native_count=k
    else:
        raise ValueError(f"unsupported bandit method: {method}")
    result, record = _record(f"bandit_{method}",context,
        lambda: select_action(method,alpha,beta,ids_samples=ids_samples,
                              seed=context.algorithm_seed),
        phase="inference", count_updates={"posterior_mc_draws":int(draws),"inference_actions":1},
        test_episodes=None,
        notes="Single decision call; posterior_mc_draws counts scalar Beta variates, not episodes.")
    from dataclasses import replace
    record=replace(record,native_work_unit=native_unit,native_work_count=int(native_count)).validate()
    return result,record


def measure_bmps_multi_decision(alpha,beta,cost,weights,*,context: ExecutionContext,
                                mc_samples: int=20000,horizon: int=25):
    """Measure one multi-arm BMPS feature/action decision."""
    from .bmps import bmps_multi_action
    k=len(np.asarray(alpha))
    if isinstance(mc_samples,bool) or not isinstance(mc_samples,int) or mc_samples<2:
        raise ValueError("mc_samples must be an integer >= 2")
    result,record=_record("bmps_multi",context,
        lambda: bmps_multi_action(alpha,beta,cost,weights,mc_samples=mc_samples,
                                  seed=context.algorithm_seed,horizon=horizon),
        phase="inference", count_updates={"posterior_mc_draws":mc_samples*k,"inference_actions":1},
        test_episodes=None,
        notes="One decision; posterior_mc_draws counts scalar Beta variates across arms.")
    from dataclasses import replace
    record=replace(record,native_work_unit="bmps_posterior_arm_draws",
                   native_work_count=int(mc_samples*k)).validate()
    return result,record


def measure_exact_dp(alpha,beta,cost,horizon,*,context: ExecutionContext):
    """Measure exact-DP call and capture its reported cache-state count."""
    from .bmps import exact_meta_dp
    result,record=_record("exact_meta_dp",context,
        lambda: exact_meta_dp(alpha,beta,cost,horizon),
        phase="inference", count_updates={"inference_actions":0},
        test_episodes=None,
        notes="DP state count is populated from exact_meta_dp cache_info after execution; no environment action is executed by the solver.")
    # Rebuild immutable record with measured expanded-state count.
    from dataclasses import replace
    record=replace(record,dp_states_expanded=int(result["states"]),
                   native_work_unit="exact_dp_memoized_states",
                   native_work_count=int(result["states"])).validate()
    return result,record


def measure_bmps_episode(seed,weights,*,context: ExecutionContext,arms=3,horizon=25,
                         cost=.02,mc_samples=4000):
    """Measure one stochastic BMPS episode with transparent derived counters."""
    from .bmps import run_bmps_multi_episode
    if isinstance(seed,bool) or not isinstance(seed,(int,np.integer)) or int(seed)!=context.algorithm_seed:
        raise ValueError("episode seed must match context.algorithm_seed for auditable provenance")
    result,record=_record("bmps_multi_episode",context,
        lambda: run_bmps_multi_episode(seed,weights,arms=arms,horizon=horizon,
                                       cost=cost,mc_samples=mc_samples),
        phase="inference", test_episodes=1,
        notes="Action count and feature-MC draws derived from returned computation count and horizon.")
    computations=int(result[1]); decisions=computations + int(computations < horizon-1)
    from dataclasses import replace
    draws=decisions*mc_samples*arms
    record=replace(record, inference_actions=decisions,
                   posterior_mc_draws=draws,
                   native_work_unit="bmps_posterior_arm_draws",
                   native_work_count=draws).validate()
    return result,record


def measure_dqn_train(agent,*,cost:float,context: ExecutionContext,steps:int|None=None):
    """Measure DQN training using counters reported by the agent itself."""
    if int(agent.seed)!=context.algorithm_seed:
        raise ValueError("context.algorithm_seed must match the DQN agent training seed")
    before_steps=int(agent.training_steps)
    result,record=_record("dqn_train_variant",context,
        lambda: agent.train(cost=cost,steps=steps),
        phase="training", test_episodes=None,
        notes="Training counters come from agent.train; this DQN remains an explicit variant, not author-code reproduction.")
    from dataclasses import replace
    executed_steps=int(agent.training_steps)-before_steps
    record=replace(record,training_env_steps=executed_steps,
                   training_episodes=int(result["episodes_completed"]),
                   inference_actions=0,
                   native_work_unit="dqn_environment_steps",
                   native_work_count=executed_steps).validate()
    return result,record


def measure_dqn_evaluation(agent,*,cost:float,episodes:int,seed:int,
                            context: ExecutionContext):
    """Measure DQN evaluation; inference actions include computation and STOP."""
    if int(agent.seed)!=context.algorithm_seed:
        raise ValueError("context.algorithm_seed must identify the evaluated DQN agent seed")
    result,record=_record("dqn_evaluation_variant",context,
        lambda: agent.evaluate(cost=cost,episodes=episodes,seed=seed),
        phase="inference", test_episodes=episodes,
        notes="Inference actions = sum(computations) + one terminal decision per episode.")
    from dataclasses import replace
    actions=int(np.asarray(result["computations"],dtype=np.int64).sum())+episodes
    record=replace(record,inference_actions=actions,
                   native_work_unit="dqn_inference_decisions",
                   native_work_count=actions).validate()
    return result,record



def validate_record_execution_context(record: ResourceRecord, context: ExecutionContext, *,
                                       label: str = "resource record") -> ResourceRecord:
    """Require a completed record to preserve the complete run identity."""
    context.validate()
    if not isinstance(record, ResourceRecord):
        raise TypeError(f"{label} must be a ResourceRecord")
    record.validate()
    fields = (
        "condition_id", "budget_mode", "test_seed_block",
        "test_seed_manifest_sha256", "evaluation_world_manifest_sha256",
        "hardware_fingerprint", "software_fingerprint", "algorithm_seed",
        "wallclock_measurement_method",
    )
    mismatches = [
        field for field in fields
        if getattr(record, field) != getattr(context, field)
    ]
    if mismatches:
        raise ValueError(f"{label} differs from execution context: " + ", ".join(mismatches))
    return record
