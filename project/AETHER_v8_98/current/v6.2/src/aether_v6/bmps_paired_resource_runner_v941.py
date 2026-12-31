"""Phase-instrumented paired BMPS/AETHER-candidate development runner (v9.41).

This is development instrumentation only. It preserves the v9.20 shared latent
world and per-arm potential-outcome coupling. The AETHER side remains the
unapproved one-step EVPI-reduction candidate from v9.19, not full AETHER.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import time
from dataclasses import asdict

import numpy as np

from .bmps import bmps_multi_action
from .aether_bmps_adapter_v919 import choose_aether_bmps_action
from .bmps_resource_accounting_v664 import ResourceRecord
from .rng_lineage_v941 import UInt32HandoffRegistry, child_uint32, seedsequence_record


def _fingerprints():
    import numpy
    import scipy
    return (
        f"{platform.system()}-{platform.release()}-{platform.machine()}-"
        f"{platform.processor() or 'processor-unspecified'}",
        f"python-{platform.python_version()}-numpy-{numpy.__version__}-scipy-{scipy.__version__}",
    )


def run_paired_development_episode_lineage_safe_v941(
    seed: int, *, arms: int = 3, horizon: int = 8, cost: float = 0.02,
    bmps_weights=(1/3, 1/3, 1/3, 1.0), mc_samples: int = 2048,
    aether_mc_samples: int = 2048,
):
    """Run both policies on shared potential outcomes and attach resource vectors.

    Timed phases are policy inference, environment update, and terminal scoring.
    Setup and whole-pipeline wall time are measured separately. CPU is the
    current-process ``time.process_time`` delta; RSS/GPU/native draw counts are
    left unknown rather than inferred from configuration values.
    """
    for name, value, minimum in (("seed", seed, 0), ("arms", arms, 2), ("horizon", horizon, 1)):
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or value < minimum:
            raise ValueError(f"{name} must be an integer >= {minimum}")
    if not np.isfinite(cost) or cost <= 0:
        raise ValueError("cost must be finite and positive")
    if isinstance(mc_samples, (bool, np.bool_)) or not isinstance(mc_samples, (int, np.integer)) or mc_samples < 128:
        raise ValueError("mc_samples must be an integer >= 128")
    if isinstance(aether_mc_samples, (bool, np.bool_)) or not isinstance(aether_mc_samples, (int, np.integer)) or aether_mc_samples < 128:
        raise ValueError("aether_mc_samples must be an integer >= 128")

    pipeline_start = time.perf_counter()
    cpu_start = time.process_time()
    setup_start = time.perf_counter()
    root = np.random.SeedSequence(int(seed))
    world_ss, potential_ss, bmps_ss, aether_ss = root.spawn(4)
    lineage_registry = UInt32HandoffRegistry()
    rng_lineage = {
        "root": seedsequence_record(root, role="development_root"),
        "world": seedsequence_record(world_ss, role="shared_latent_world"),
        "potential_outcomes": seedsequence_record(potential_ss, role="shared_potential_outcomes"),
        "bmps_decisions": seedsequence_record(bmps_ss, role="bmps_decision_parent"),
        "aether_decisions": seedsequence_record(aether_ss, role="aether_candidate_decision_parent"),
        "legacy_uint32_handoffs": [],
        "collision_policy": "global_within_paired_episode_across_both_methods",
    }
    theta = np.random.default_rng(world_ss).beta(1.0, 1.0, size=int(arms))
    potential = np.random.default_rng(potential_ss).random((int(arms), int(horizon))) < theta[:, None]
    setup_end = time.perf_counter()
    setup_seconds = setup_end - setup_start
    clock_resolution = time.get_clock_info("perf_counter").resolution
    phase_events = []

    def add_event(name, start, end):
        if end <= start:
            return
        phase_events.append({
            "invocation_index": len(phase_events), "phase_name": name,
            "start_offset_seconds": start - pipeline_start,
            "end_offset_seconds": end - pipeline_start,
            "duration_seconds": end - start, "status": "completed",
            "monotonic_clock": "perf_counter",
            "monotonic_resolution_seconds": clock_resolution,
            "process_cpu_seconds": None, "process_id": os.getpid(),
            "exception_type": None, "measurement_scope": "current_process_phase",
        })
    add_event("setup", setup_start, setup_end)

    def run_one(method):
        alpha = np.ones(int(arms)); beta = np.ones(int(arms))
        pulls = np.zeros(int(arms), dtype=int)
        n = 0; spent = 0.0
        inference_seconds = 0.0; environment_seconds = 0.0
        decision_parent = bmps_ss if method == "bmps" else aether_ss
        while n < int(horizon) - 1:
            decision_seed, decision_lineage = child_uint32(
                decision_parent, role=f"{method}_decision_{n}", registry=lineage_registry
            )
            rng_lineage["legacy_uint32_handoffs"].append({
                **decision_lineage, "seed_uint32": decision_seed
            })
            t0 = time.perf_counter()
            if method == "bmps":
                action, _ = bmps_multi_action(
                    alpha, beta, float(cost), bmps_weights,
                    mc_samples=int(mc_samples), seed=decision_seed, horizon=int(horizon),
                )
            else:
                out = choose_aether_bmps_action(
                    alpha, beta, float(cost), int(horizon) - 1 - n,
                    mc_samples=int(aether_mc_samples), seed=decision_seed,
                )
                action = out.action
            t1_decision = time.perf_counter()
            inference_seconds += t1_decision - t0
            add_event("inference", t0, t1_decision)
            if action is None:
                break
            arm = int(action)
            if arm < 0 or arm >= int(arms):
                raise RuntimeError("policy returned illegal arm")
            t1 = time.perf_counter()
            j = int(pulls[arm]); y = int(potential[arm, j])
            pulls[arm] += 1; alpha[arm] += y; beta[arm] += 1 - y
            n += 1; spent += float(cost)
            t2 = time.perf_counter()
            environment_seconds += t2 - t1
            add_event("environment", t1, t2)
        scoring_start = time.perf_counter()
        chosen = int(np.argmax(alpha / (alpha + beta)))
        net_reward = float(theta[chosen] - spent)
        scoring_end = time.perf_counter()
        scoring_seconds = scoring_end - scoring_start
        add_event("scoring", scoring_start, scoring_end)
        cpu_seconds = None  # populated below from enclosing process delta, not per-method
        record = {
            "net_reward": net_reward, "computations": n, "chosen_arm": chosen,
            "posterior_alpha": alpha.tolist(), "posterior_beta": beta.tolist(),
            "pulls_per_arm": pulls.tolist(), "cost_spent": spent,
            "phase_seconds": {"inference": inference_seconds,
                              "environment": environment_seconds,
                              "scoring": scoring_seconds},
        }
        return record

    bmps = run_one("bmps")
    candidate = run_one("aether")
    pipeline_wall = time.perf_counter() - pipeline_start
    process_cpu = time.process_time() - cpu_start
    hardware, software = _fingerprints()
    world_manifest = hashlib.sha256(
        np.asarray(theta, dtype="<f8").tobytes() + np.asarray(potential, dtype=np.uint8).tobytes()
    ).hexdigest()

    records = {}
    for method_id, outcome in (("bmps_multi_episode", bmps), ("aether_one_step_evpi_candidate_v919", candidate)):
        phases = outcome["phase_seconds"]
        trace = json.dumps(phase_events, sort_keys=True, separators=(",", ":"))
        records[method_id] = ResourceRecord(
            method_id=method_id, condition_id=f"arms{arms}_h{horizon}_cost{cost:g}",
            budget_mode="equal_simulation", test_seed_block=f"development-seed-{int(seed)}",
            hardware_fingerprint=hardware, software_fingerprint=software,
            evaluation_world_manifest_sha256=world_manifest,
            setup_seconds=setup_seconds, inference_seconds=phases["inference"],
            environment_seconds=phases["environment"], scoring_seconds=phases["scoring"],
            end_to_end_wall_seconds=pipeline_wall, cpu_seconds=process_cpu,
            cpu_measurement_method="time.process_time_current_process_shared_pair",
            wallclock_measurement_method="time.perf_counter_current_process_pipeline",
            phase_event_trace_json=trace,
            phase_event_trace_sha256=hashlib.sha256(trace.encode("utf-8")).hexdigest(),
            algorithm_seed=int(seed),
            notes=("Development-only paired runner; process CPU and whole-pair wall time "
                   "are shared-pair measurements and are intentionally not attributed per method. "
                   "RSS/GPU/native draw counts unknown. AETHER method is one-step EVPI candidate only."),
        ).validate()

    return {
        "seed": int(seed), "bmps": bmps, "aether_candidate": candidate,
        "rng_lineage": rng_lineage,
        "legacy_uint32_handoff_count": len(lineage_registry.seen),
        "shared_world": True, "shared_per_arm_potential_outcomes": True,
        "classification": "development_pairing_smoke_not_confirmatory",
        "resource_records": {k: asdict(v) for k, v in records.items()},
        "measurement_scope": "setup and per-method phase durations; pipeline wall and CPU shared across paired run",
        "rng_lineage_scope": "development paired episode only; not a global historical disjointness proof",
    }
