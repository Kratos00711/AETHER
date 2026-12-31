"""Development-only, order-balanced resource pilot for BMPS vs depth-2.

Uses four fixed synthetic worlds, fresh spawned processes per method, a shared
SQLite uint32 handoff registry, and records resource fields only. It does not
save rewards, compare outcomes, generate roots, or authorize confirmatory work.
"""
from __future__ import annotations

import hashlib
import json
import platform
import sys
import argparse
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from aether_v6.bmps import bmps_multi_action
from aether_v6.bmps_bounded_lookahead_v926 import choose_bounded_lookahead_action
from aether_v6.baseline_instrumentation_v668 import ExecutionContext, _record
from aether_v6.bmps_resource_accounting_v664 import ResourceCaps
from aether_v6.development_rng_manifest_v945 import (
    DevelopmentManifestBoundRNGServiceV945,
    canonical_development_manifest_sha256,
)
from aether_v6.isolated_lifecycle_v700 import run_isolated_comparator
from aether_v6.resource_parity_panel_v945 import run_resource_parity_panel_v945
from aether_v6.rng_handoff_registry_v944 import SQLiteUInt32HandoffRegistry


class _DevBindings:
    """Development-only facade that persists effective BMPS seed handoffs."""

    handoff_scope = "shared_sqlite_manifest_registry"

    def __init__(self, manifest, manifest_hash, protocol_hash, registry_path):
        self.service = DevelopmentManifestBoundRNGServiceV945.from_synthetic_manifest(
            manifest, expected_manifest_sha256=manifest_hash,
            expected_protocol_sha256=protocol_hash,
        )
        self.registry = SQLiteUInt32HandoffRegistry(registry_path)

    def uint32_seed(self, *, root_id, role, purpose):
        rng, lineage = self.service.issue(root_id=root_id, role=role, purpose=purpose)
        seed = int(rng.integers(0, 2**32, dtype=np.uint32))
        self.registry.register(manifest_sha256=self.service.manifest_sha256,
                               seed_uint32=seed, root_id=root_id,
                               role=role, purpose=purpose)
        return seed, {**lineage, "seed_uint32": seed,
                      "handoff_scope": self.handoff_scope}


def _software_fingerprint():
    import numpy, scipy
    payload = {"python": sys.version, "platform": platform.platform(),
               "numpy": numpy.__version__, "scipy": scipy.__version__}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def _method_call(method_id, *, theta, potential, manifest, manifest_hash,
                 protocol_hash, registry_path, policy_root_id, context,
                 arms, horizon, cost, mc_samples):
    def work():
        alpha = np.ones(arms, dtype=int); beta = np.ones(arms, dtype=int)
        pulls = np.zeros(arms, dtype=int); actions = 0; work_count = 0
        bindings = None
        if method_id == "bmps":
            bindings = _DevBindings(manifest, manifest_hash, protocol_hash,
                                    registry_path)
        while actions < horizon - 1:
            if method_id == "bmps":
                seed, _ = bindings.uint32_seed(
                    root_id=policy_root_id, role="policy",
                    purpose=f"resource-pilot-decision-{actions}")
                arm, _ = bmps_multi_action(
                    alpha, beta, cost, (1/3, 1/3, 1/3, 1.0),
                    mc_samples=mc_samples, seed=seed, horizon=horizon)
                if arm is None:
                    break
                work_count += mc_samples * arms
            else:
                choice = choose_bounded_lookahead_action(
                    alpha, beta, cost, horizon - 1 - actions,
                    lookahead_depth=2, max_states=100_000)
                arm = choice["action"]
                work_count += int(choice["states_expanded"])
                if arm is None:
                    break
            arm = int(arm)
            outcome = int(potential[arm, pulls[arm]])
            pulls[arm] += 1
            alpha[arm] += outcome
            beta[arm] += 1 - outcome
            actions += 1
        return {"inference_actions": actions, "native_work_count": work_count}

    counts = {"inference_actions": 0}
    if method_id == "bmps":
        counts["posterior_mc_draws"] = 0
    else:
        counts["dp_states_expanded"] = 0
    output, record = _record(
        method_id, context, work, phase="inference", count_updates=counts,
        test_episodes=1,
        notes="Development resource-only run on shared fixed synthetic world; no reward returned.",
    )
    if method_id == "bmps":
        record = replace(record,
            posterior_mc_draws=int(output["native_work_count"]),
            inference_actions=int(output["inference_actions"]),
            native_work_unit="bmps_posterior_arm_draws",
            native_work_count=int(output["native_work_count"])).validate()
    else:
        record = replace(record,
            dp_states_expanded=int(output["native_work_count"]),
            inference_actions=int(output["inference_actions"]),
            native_work_unit="bounded_depth2_dp_states",
            native_work_count=int(output["native_work_count"])).validate()
    return output, record


def run(output_dir: Path, *, replicates: int = 4, seed_base: int = 9_610_000_000):
    if isinstance(replicates, bool) or not isinstance(replicates, int) or replicates < 2:
        raise ValueError("replicates must be an integer >= 2")
    prior_manifest = json.loads((ROOT / "publication" / "development_pilots" /
        "v949_bmps_fullgrid_variance" / "DEVELOPMENT_ONLY_MANIFEST.json").read_text(encoding="utf-8"))
    protocol_hash = prior_manifest["protocol_sha256"]
    roots = []
    for rep in range(replicates):
        base = seed_base + rep * 3
        roots.extend([
            {"root_id": f"v950-rep{rep}-env", "rng_role": "environment", "seed": base},
            {"root_id": f"v950-rep{rep}-pot", "rng_role": "potential_outcomes", "seed": base + 1},
            {"root_id": f"v950-rep{rep}-policy", "rng_role": "policy", "seed": base + 2},
        ])
    manifest = {
        "schema": "aether.synthetic-development-rng-manifest.v1",
        "classification": "development_synthetic_only",
        "execution_stage": "development",
        "manifest_id": f"aether-v950-bmps-depth2-resource-only-r{replicates}-base{seed_base}",
        "protocol_sha256": protocol_hash,
        "confirmatory_authorization": False,
        "seed_source": "caller_supplied_fixed_synthetic_values",
        "roots": roots,
    }
    inventory_path = ROOT.parents[2] / "AETHER_COMPLETE_SEED_CANDIDATE_INVENTORY.json"
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    archived_literals = {int(row["value"]) for row in inventory["explicit_seed_literals"]
                         if str(row["value"]).isdigit()}
    overlaps = sorted(archived_literals.intersection(row["seed"] for row in roots))
    if overlaps:
        raise RuntimeError(f"development roots overlap archived exact literals: {overlaps}")
    manifest_hash = canonical_development_manifest_sha256(manifest)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "DEVELOPMENT_ONLY_MANIFEST.json").write_text(
        json.dumps({**manifest, "manifest_sha256": manifest_hash}, indent=2) + "\n",
        encoding="utf-8")
    registry_path = output_dir / "uint32_handoffs.sqlite"
    h = 25; arms = 3; cost = .01; mc_samples = 512
    software = _software_fingerprint()
    hardware = hashlib.sha256(platform.platform().encode()).hexdigest()
    world_service = DevelopmentManifestBoundRNGServiceV945.from_synthetic_manifest(
        manifest, expected_manifest_sha256=manifest_hash,
        expected_protocol_sha256=protocol_hash)
    rows = []
    for rep in range(replicates):
        env_rng, env_lineage = world_service.issue(
            root_id=f"v950-rep{rep}-env", role="environment", purpose="shared-beta-world")
        pot_rng, pot_lineage = world_service.issue(
            root_id=f"v950-rep{rep}-pot", role="potential_outcomes", purpose="shared-potential-outcomes")
        theta = env_rng.beta(1.0, 1.0, size=arms)
        potential = pot_rng.random((arms, h - 1)) < theta[:, None]
        world_hash = hashlib.sha256(np.asarray(theta, dtype="<f8").tobytes()
                                    + potential.astype(np.uint8).tobytes()).hexdigest()
        world_manifest_hash = hashlib.sha256(
            f"{manifest_hash}:{rep}:{world_hash}".encode()).hexdigest()
        context_common = dict(
            condition_id="bmps-vs-depth2-k3-h25-cost0.01-resource-only",
            budget_mode="equal_wallclock", test_seed_block=f"v950-dev-world-{rep}",
            test_seed_manifest_sha256=manifest_hash,
            evaluation_world_manifest_sha256=world_manifest_hash,
            hardware_fingerprint=hardware, software_fingerprint=software,
            wallclock_measurement_method="spawn_worker_outer_perf_counter")
        contexts = {
            name: ExecutionContext(**context_common, algorithm_seed=rep + (100 if name == "bmps" else 0))
            for name in ("bmps", "depth2")
        }
        calls = {
            "bmps": lambda t=theta.copy(), p=potential.copy(), r=rep, c=contexts["bmps"]:
                _method_call("bmps", theta=t, potential=p, manifest=manifest,
                    manifest_hash=manifest_hash, protocol_hash=protocol_hash,
                    registry_path=str(registry_path), policy_root_id=f"v950-rep{r}-policy",
                    context=c, arms=arms, horizon=h, cost=cost, mc_samples=mc_samples),
            "depth2": lambda t=theta.copy(), p=potential.copy(), c=contexts["depth2"]:
                _method_call("depth2", theta=t, potential=p, manifest=manifest,
                    manifest_hash=manifest_hash, protocol_hash=protocol_hash,
                    registry_path=str(registry_path), policy_root_id="unused-depth2",
                    context=c, arms=arms, horizon=h, cost=cost, mc_samples=mc_samples),
        }
        order = ["bmps", "depth2"] if rep % 2 == 0 else ["depth2", "bmps"]
        panel = run_resource_parity_panel_v945(
            calls, contexts=contexts, expected_method_ids=order,
            required_fields=("test_episodes", "end_to_end_wall_seconds", "cpu_seconds", "peak_rss_bytes"),
            caps=ResourceCaps(end_to_end_wall_seconds=120.0, cpu_seconds=120.0,
                              peak_rss_bytes=2_000_000_000),
            timeout_seconds=120.0, sample_interval_seconds=0.02)
        rows.append({"replicate": rep, "world_sha256": world_hash,
                     "world_lineage": [env_lineage, pot_lineage],
                     "order": order, "panel": panel})
    result = {
        "schema": "aether.bmps-depth2-resource-only-development-pilot.v950",
        "classification": "development_only_resource_measurement_not_outcome_comparison",
        "confirmatory_authorization": False,
        "protocol_parameters": {"arms": arms, "horizon": h, "cost": cost,
                                 "mc_samples": mc_samples, "replicates": replicates},
        "order_balance": f"alternating method order across {replicates} fixed synthetic worlds",
        "outcomes_saved_or_compared": False,
        "manifest_sha256": manifest_hash,
        "exact_literal_overlap_count": len(overlaps),
        "rows": rows,
        "rng_registry_audit": SQLiteUInt32HandoffRegistry(registry_path).audit_record(
            manifest_sha256=manifest_hash),
        "eligible_for_canonical_resource_parity": False,
        "limitations": ["single local platform", "four synthetic worlds only",
                        "resource smoke/pilot; no canonical protocol approval",
                        "caps are pilot ceilings, not approved study caps"],
    }
    (output_dir / "RESOURCE_ONLY_RESULT.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--replicates", type=int, default=4)
    parser.add_argument("--seed-base", type=int, default=9_610_000_000)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or (Path(__file__).resolve().parents[1] / "publication" /
        "development_pilots" / "v950_bmps_depth2_resource_only")
    run(output, replicates=args.replicates, seed_base=args.seed_base)
