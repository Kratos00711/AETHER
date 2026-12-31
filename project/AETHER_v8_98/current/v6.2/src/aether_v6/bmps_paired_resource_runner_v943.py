"""Manifest-bound paired BMPS/AETHER-candidate development runner (v9.43).

Uses v9.42 role-scoped streams. The AETHER side remains the one-step EVPI
candidate, not the full THINK-PROBE-ACT method. No confirmatory run is enabled
unless the v9.38 gate has already authorized construction of the service.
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
from .rng_manifest_integration_v943 import ManifestRNGBindings


def _fingerprints():
    import scipy
    return (f"{platform.system()}-{platform.release()}-{platform.machine()}-{platform.processor() or 'processor-unspecified'}",
            f"python-{platform.python_version()}-numpy-{np.__version__}-scipy-{scipy.__version__}")


def run_paired_manifest_bound_development_episode_v943(
    bindings: ManifestRNGBindings, *, environment_root_id: str,
    potential_root_id: str, bmps_policy_root_id: str, aether_policy_root_id: str,
    arms: int = 3, horizon: int = 8, cost: float = 0.02,
    bmps_weights=(1/3, 1/3, 1/3, 1.0), mc_samples: int = 2048,
    aether_mc_samples: int = 2048,
):
    """Run a paired episode using four independently declared manifest roots."""
    for name, value, minimum in (("arms", arms, 2), ("horizon", horizon, 1)):
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or value < minimum:
            raise ValueError(f"{name} must be an integer >= {minimum}")
    if not np.isfinite(cost) or cost <= 0:
        raise ValueError("cost must be finite and positive")
    if mc_samples < 128 or aether_mc_samples < 128:
        raise ValueError("Monte Carlo sample counts must be >= 128")

    start = time.perf_counter(); cpu_start = time.process_time()
    import os
    clock_resolution = time.get_clock_info("perf_counter").resolution
    world_rng, world_rec = bindings.generator(root_id=environment_root_id, role="environment", purpose="paired-latent-world")
    potential_rng, potential_rec = bindings.generator(root_id=potential_root_id, role="potential_outcomes", purpose="paired-potential-outcomes")
    theta = world_rng.beta(1.0, 1.0, size=int(arms))
    potential = potential_rng.random((int(arms), int(horizon))) < theta[:, None]
    phase_events = {"bmps": [], "aether": []}

    def add_event(method, phase, t0, t1):
        if t1 <= t0: return
        phase_events[method].append({
            "invocation_index": len(phase_events[method]), "phase_name": phase,
            "start_offset_seconds": t0-start, "end_offset_seconds": t1-start,
            "duration_seconds": t1-t0, "status": "completed",
            "monotonic_clock": "perf_counter", "monotonic_resolution_seconds": clock_resolution,
            "process_cpu_seconds": None, "process_id": os.getpid(),
            "exception_type": None, "measurement_scope": "current_process_phase"})

    def run_one(method):
        alpha = np.ones(int(arms)); beta = np.ones(int(arms)); pulls = np.zeros(int(arms), dtype=int)
        n = 0; spent = 0.0; inference = environment = scoring = 0.0
        policy_root = bmps_policy_root_id if method == "bmps" else aether_policy_root_id
        role = "policy"
        while n < int(horizon) - 1:
            decision_seed, handoff = bindings.uint32_seed(
                root_id=policy_root, role=role, purpose=f"{method}-decision-{n}")
            t0 = time.perf_counter()
            if method == "bmps":
                action, _ = bmps_multi_action(alpha, beta, float(cost), bmps_weights,
                    mc_samples=int(mc_samples), seed=decision_seed, horizon=int(horizon))
            else:
                out = choose_aether_bmps_action(alpha, beta, float(cost), int(horizon)-1-n,
                    mc_samples=int(aether_mc_samples), seed=decision_seed)
                action = out.action
            t1 = time.perf_counter(); inference += t1-t0
            add_event(method, "inference", t0, t1)
            if action is None: break
            arm = int(action)
            if arm < 0 or arm >= int(arms): raise RuntimeError("policy returned illegal arm")
            e0 = time.perf_counter(); j = int(pulls[arm]); y = int(potential[arm, j])
            pulls[arm] += 1; alpha[arm] += y; beta[arm] += 1-y; n += 1; spent += float(cost)
            e1 = time.perf_counter(); environment += e1-e0
            add_event(method, "environment", e0, e1)
        s0 = time.perf_counter(); posterior_means = alpha/(alpha+beta)
        chosen = int(np.argmax(posterior_means))
        posterior_net = float(posterior_means[chosen]-spent)
        latent_net = float(theta[chosen]-spent)
        s1 = time.perf_counter(); scoring = s1-s0
        add_event(method, "scoring", s0, s1)
        return {"net_reward": latent_net,
                "posterior_expected_reward": float(posterior_means[chosen]),
                "latent_world_expected_reward": float(theta[chosen]),
                "posterior_expected_net_reward": posterior_net,
                "latent_world_net_reward": latent_net,
                "reward_semantics": "posterior and latent-world expectations for same posterior-selected arm; no sampled terminal reward",
                "computations": n, "chosen_arm": chosen,
                "posterior_alpha": alpha.tolist(), "posterior_beta": beta.tolist(),
                "pulls_per_arm": pulls.tolist(), "cost_spent": spent,
                "phase_seconds": {"inference": inference, "environment": environment, "scoring": scoring}}

    bmps = run_one("bmps"); candidate = run_one("aether")
    wall = time.perf_counter()-start; cpu = time.process_time()-cpu_start
    hardware, software = _fingerprints()
    world_hash = hashlib.sha256(np.asarray(theta, dtype="<f8").tobytes()+np.asarray(potential,dtype=np.uint8).tobytes()).hexdigest()
    records = {}
    for mid, outcome in (("bmps_multi_episode", bmps), ("aether_one_step_evpi_candidate_v919", candidate)):
        p = outcome["phase_seconds"]
        trace = json.dumps(phase_events["bmps" if mid.startswith("bmps") else "aether"], sort_keys=True, separators=(",", ":"))
        records[mid] = asdict(ResourceRecord(
            method_id=mid, condition_id=f"arms{arms}_h{horizon}_cost{cost:g}", budget_mode="equal_simulation",
            test_seed_block="manifest-bound-development-fixture", hardware_fingerprint=hardware,
            software_fingerprint=software, evaluation_world_manifest_sha256=world_hash,
            setup_seconds=0.0, inference_seconds=p["inference"], environment_seconds=p["environment"],
            scoring_seconds=p["scoring"], end_to_end_wall_seconds=wall, cpu_seconds=cpu,
            cpu_measurement_method="time.process_time_current_process_shared_pair",
            wallclock_measurement_method="time.perf_counter_current_process_pipeline",
            phase_event_trace_json=trace, phase_event_trace_sha256=hashlib.sha256(trace.encode()).hexdigest(),
            algorithm_seed=None, notes="Manifest-bound development integration; pair wall/CPU shared; RSS/GPU/native draws unknown; AETHER is one-step EVPI candidate only.",
        ).validate())
    return {"bmps": bmps, "aether_candidate": candidate,
            "rng_manifest": {"environment": world_rec, "potential_outcomes": potential_rec,
                              "service_audit": bindings.audit_record()},
            "shared_world": True, "shared_per_arm_potential_outcomes": True,
            "classification": "manifest_bound_development_integration_not_confirmatory",
            "resource_records": records, "phase_events": phase_events,
            "measurement_scope": "per-method phases; process CPU and wall time shared across paired run"}
