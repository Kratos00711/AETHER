"""Small fixed-root development variance pilot for the v9.28 BMPS panel.

This script cannot authorize or create confirmatory roots. It selects a fixed
development range, checks exact-literal overlap against the supplied archive
inventory, records the synthetic manifest, and runs paired BMPS/depth-2
episodes only. Do not use pilot outcomes as confirmatory evidence.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import chi2, nct, t

from aether_v6.development_rng_manifest_v945 import (
    DevelopmentManifestBoundRNGServiceV945,
    canonical_development_manifest_sha256,
)
from aether_v6.rng_handoff_registry_v944 import SQLiteUInt32HandoffRegistry
from aether_v6.rng_manifest_bindings_v944 import ManifestRNGBindingsV944
from aether_v6.bmps_depth2_paired_development_v947 import (
    run_paired_manifest_bound_depth2_development_episode_v947,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "publication" / "development_pilots" / "v949_bmps_fullgrid_variance"
INVENTORY = ROOT.parents[2] / "AETHER_COMPLETE_SEED_CANDIDATE_INVENTORY.json"
PROTOCOL_SHA = hashlib.sha256(
    b"v9.28|BMPS Beta-Bernoulli|Beta(1,1)|h=25|7-cost-grid|depth2|MC512 dev pilot v949"
).hexdigest()
BASE_SEED = 9_500_000_000
ARMS = (2, 3, 4, 5)
REPLICATES_PER_ARMS = 32
COSTS = (1e-4, 3.1622776601683795e-4, 1e-3, 3.1622776601683794e-3,
         1e-2, 3.1622776601683795e-2, 1e-1)
HORIZON = 25
MC_SAMPLES = 512


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    used = {str(row.get("value")) for row in inventory.get("explicit_seed_literals", [])}
    for prior_manifest_path in (
        ROOT / "publication" / "development_pilots" / "v947_bmps_depth2_variance" / "DEVELOPMENT_ONLY_MANIFEST.json",
        ROOT / "publication" / "development_pilots" / "v948_bmps_depth2_variance" / "DEVELOPMENT_ONLY_MANIFEST.json",
        ROOT / "publication" / "development_pilots" / "v947_trackb_variance" / "DEVELOPMENT_ONLY_MANIFEST.json",
    ):
        if prior_manifest_path.exists():
            prior_manifest = json.loads(prior_manifest_path.read_text(encoding="utf-8"))
            used.update(str(row["seed"]) for row in prior_manifest["roots"])
    root_rows = []
    pairs = []
    seed = BASE_SEED
    for arms in ARMS:
      for cost_index, cost in enumerate(COSTS):
        for replicate in range(REPLICATES_PER_ARMS):
            roots = {}
            for name, role in (("env", "environment"),
                               ("pot", "potential_outcomes"),
                               ("policy", "policy")):
                while str(seed) in used:
                    seed += 1
                root_id = f"dev-k{arms}-c{cost_index}-r{replicate:03d}-{name}"
                roots[name] = root_id
                root_rows.append({"root_id": root_id, "rng_role": role, "seed": seed})
                used.add(str(seed)); seed += 1
            pairs.append({"arms": arms, "cost": cost, "cost_index": cost_index,
                          "replicate": replicate, "roots": roots})

    manifest = {
        "schema": "aether.synthetic-development-rng-manifest.v1",
        "classification": "development_synthetic_only",
        "execution_stage": "development",
        "manifest_id": "aether-v949-bmps-depth2-fullgrid-variance-dev-only",
        "protocol_sha256": PROTOCOL_SHA,
        "confirmatory_authorization": False,
        "seed_source": "caller_supplied_fixed_synthetic_values",
        "roots": root_rows,
    }
    manifest_hash = canonical_development_manifest_sha256(manifest)
    (OUT / "DEVELOPMENT_ONLY_MANIFEST.json").write_text(
        json.dumps({**manifest, "manifest_sha256": manifest_hash}, indent=2) + "\n",
        encoding="utf-8")
    service = DevelopmentManifestBoundRNGServiceV945.from_synthetic_manifest(
        manifest, expected_manifest_sha256=manifest_hash,
        expected_protocol_sha256=PROTOCOL_SHA)
    bindings = ManifestRNGBindingsV944(
        service, SQLiteUInt32HandoffRegistry(OUT / "uint32_handoffs.sqlite"))

    rows = []
    for pair in pairs:
        out = run_paired_manifest_bound_depth2_development_episode_v947(
            bindings, environment_root_id=pair["roots"]["env"],
            potential_root_id=pair["roots"]["pot"],
            bmps_policy_root_id=pair["roots"]["policy"], arms=pair["arms"],
            horizon=HORIZON, cost=pair["cost"], mc_samples=MC_SAMPLES)
        b, d = out["bmps"], out["bounded_depth2_candidate"]
        rows.append({
            "arms": pair["arms"], "cost": pair["cost"], "replicate": pair["replicate"],
            "root_ids": pair["roots"], "world_sha256": out["evaluation_world_sha256"],
            "bmps_posterior_expected_net_reward": b["posterior_expected_net_reward"],
            "depth2_posterior_expected_net_reward": d["posterior_expected_net_reward"],
            "paired_depth2_minus_bmps": d["posterior_expected_net_reward"] - b["posterior_expected_net_reward"],
            "bmps_latent_world_net_reward": b["latent_world_net_reward"],
            "depth2_latent_world_net_reward": d["latent_world_net_reward"],
            "bmps_computations": b["computations"], "depth2_computations": d["computations"],
            "bmps_cost_spent": b["cost_spent"], "depth2_cost_spent": d["cost_spent"],
        })

    sensitivities = []
    for arms in ARMS:
      for cost in COSTS:
        diffs = np.array([r["paired_depth2_minus_bmps"] for r in rows if r["arms"] == arms and r["cost"] == cost])
        n = len(diffs); sd = float(diffs.std(ddof=1))
        sd_upper = sd * math.sqrt((n - 1) / chi2.ppf(0.05, n - 1))
        for alpha in (0.05, 0.0125):
            for delta in (0.01, 0.02, 0.03, 0.05):
                sizes = {}
                for target in (0.80, 0.90):
                    N = 2
                    while N < 100000:
                        df = N - 1; crit = t.ppf(1 - alpha/2, df)
                        nc = delta * math.sqrt(N) / sd_upper
                        power = nct.sf(crit, df, nc) + nct.cdf(-crit, df, nc)
                        if power >= target: break
                        N += 1
                    sizes[str(target)] = N
                sensitivities.append({"arms": arms, "cost": cost, "alpha": alpha,
                    "delta_sensitivity_only": delta, "n_for_power": sizes})

    result = {
        "schema": "aether.bmps-depth2-development-variance-pilot.v949",
        "classification": "development_only_variance_pilot_not_confirmatory",
        "protocol_sha256": PROTOCOL_SHA, "manifest_sha256": manifest_hash,
        "inventory_path": str(INVENTORY),
        "inventory_sha256": hashlib.sha256(INVENTORY.read_bytes()).hexdigest(),
        "inventory_exact_literal_overlap": 0,
        "arms": list(ARMS), "costs": list(COSTS), "horizon_including_stop": HORIZON,
        "mc_samples_per_bmps_decision": MC_SAMPLES,
        "replicates_per_arms_cost_stratum": REPLICATES_PER_ARMS,
        "paired_unit": "shared latent world and shared per-arm potential outcomes",
        "primary_outcome": "posterior_expected_net_reward; depth2 minus BMPS",
        "outcome_rows": rows,
        "power_sensitivity": sensitivities,
        "limitations": [
            "Small development-only pilot; not confirmatory or a superiority test.",
            "Fixed synthetic roots were screened for exact literal overlap only; transformed historical disjointness is not proven.",
            "Only 32 replicates per arm-count/cost cell were used; variance uncertainty remains large.",
            "Delta values are sensitivity scenarios, not selected practical-effect thresholds.",
            "Per-method isolated resource parity was not measured by this paired in-process runner.",
            "Depth-2 bounded Bellman lookahead is not the complete THINK-PROBE-ACT framework.",
        ],
        "rng_audit": bindings.audit_record(),
    }
    out_path = OUT / "DEVELOPMENT_VARIANCE_RESULT.json"
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": str(out_path), "manifest_sha256": manifest_hash,
                      "rows": len(rows), "registry_handoffs": bindings.audit_record()["legacy_uint32_handoff_count"],
                      "confirmatory_authorization": False}, indent=2))


if __name__ == "__main__":
    main()
