"""Aggregate and analyze the completed v6.44 checkpointed UCT replication."""
from __future__ import annotations
import hashlib, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CHECKPOINT_ROOT = ROOT / "results/dev/uct_v6_44_checkpoints"
OUTPUT = ROOT / "results/dev/uct_effort_adjusted_replication_v6_44.json"
BOOTSTRAPS = 2000
BOOT_SEED = 6442026
GRID = (0.5, float(np.sqrt(2.0)), 2.0)
MODELS = ("correlated_gaussian", "uncorrelated_uniform")
DEPTHS = (3, 4)
WORLDS = 96
REPLICATES = 8
COVARIATES = ("tree_nodes_total", "search_wall_seconds")


def load_and_verify():
    manifest = json.loads((CHECKPOINT_ROOT / "manifest.json").read_text())
    if manifest["expected_units"] != 1152 or len(manifest["completed_units"]) != 1152:
        raise ValueError("Checkpoint set incomplete; aggregation prohibited")
    candidates, policies = [], []
    for uid, entry in sorted(manifest["completed_units"].items()):
        p = CHECKPOINT_ROOT / entry["path"]
        if not p.exists():
            raise ValueError(f"Missing checkpoint file: {uid}")
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        if digest != entry["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {uid}")
        unit = json.loads(p.read_text())
        if unit.get("unit_id") != uid or not unit.get("completed"):
            raise ValueError(f"Unit identity/completion mismatch: {uid}")
        if len(unit["candidate_records"]) != 32 or len(unit["policy_map_records"]) != 32:
            raise ValueError(f"Incomplete records: {uid}")
        candidates.extend(unit["candidate_records"])
        policies.extend(unit["policy_map_records"])
    if len(candidates) != 36_864 or len(policies) != 36_864:
        raise ValueError("Aggregate record count mismatch")
    return manifest, candidates, policies


def build_run_metrics(candidates, policies):
    cgroups = defaultdict(list); pgroups = defaultdict(dict)
    for r in candidates:
        k = (r["depth"], r["reward_model"], r["world_index"], r["exploration"], r["replicate"])
        cgroups[k].append(r)
    for r in policies:
        k = (r["depth"], r["reward_model"], r["world_index"], r["exploration"], tuple(r["leaf_key"]))
        pgroups[k][r["replicate"]] = r
    out=[]
    for k, rows in cgroups.items():
        d, model, world, c, rep = k
        if len(rows) != 4:
            raise ValueError(f"Expected 4 candidate records for run {k}")
        rows_by_leaf = {tuple(r["leaf_key"]): r for r in rows}
        disagreements=[]
        for leaf in sorted(rows_by_leaf):
            peers=pgroups[(d,model,world,c,leaf)]
            if set(peers) != set(range(REPLICATES)):
                raise ValueError(f"Missing policy maps for {(d,model,world,c,leaf)}")
            mine=peers[rep]; mine_policy=mine["policy"]; mine_visited=set(mine["visited_state_keys"])
            rates=[]
            for peer_id, other in peers.items():
                if peer_id == rep: continue
                common=mine_visited & set(other["visited_state_keys"])
                if common:
                    rates.append(sum(mine_policy[s] != other["policy"][s] for s in common)/len(common))
            if not rates:
                raise ValueError("No common visited states for policy disagreement")
            disagreements.append(float(np.mean(rates)))
        metric={
            "depth":d,"reward_model":model,"world_index":world,"exploration":c,"replicate":rep,
            "mean_four_candidate_regret":float(np.mean([r["policy_regret"] for r in rows])),
            "leave_one_run_out_common_visited_disagreement":float(np.mean(disagreements)),
        }
        for name in COVARIATES:
            metric[name]=float(np.mean([r[name] for r in rows]))
        metric["mean_tree_simulations"] = float(np.mean([r["tree_simulations"] for r in rows]))
        metric["mean_visited_state_fraction"] = float(np.mean([r["visited_state_fraction"] for r in rows]))
        out.append(metric)
    return out


def within_world_matrix(records):
    grouped=defaultdict(list)
    for r in records: grouped[r["world_index"]].append(r)
    names_all=["disagreement"]+list(COVARIATES)
    y_blocks=[]; x_blocks=[]
    for world, rows in sorted(grouped.items()):
        if len(rows) != REPLICATES:
            raise ValueError(f"World {world} has {len(rows)} run records; expected {REPLICATES}")
        y0=np.asarray([r["mean_four_candidate_regret"] for r in rows],float)
        vals=np.column_stack([
            np.asarray([r["leave_one_run_out_common_visited_disagreement"] for r in rows],float),
            *[np.asarray([r[n] for r in rows],float) for n in COVARIATES]
        ])
        y_blocks.append(y0-y0.mean())
        x_blocks.append(vals-vals.mean(axis=0,keepdims=True))
    y=np.concatenate(y_blocks)
    Xraw=np.concatenate(x_blocks,axis=0)
    scales=Xraw.std(axis=0,ddof=0)
    active=[i for i, scale in enumerate(scales) if scale >= 1e-12]
    dropped=[names_all[i] for i, scale in enumerate(scales) if scale < 1e-12]
    if 0 not in active:
        raise ValueError("Disagreement has no within-world variation")
    names=[names_all[i] for i in active]
    # Standardize using the full-sample within-world scale; bootstrap estimates
    # retain this common scale for direct coefficient comparability.
    X=Xraw[:,active]/scales[active]
    blocks=np.concatenate([np.column_stack([yb, xb[:,active]/scales[active]])[None,:,:]
                           for yb,xb in zip(y_blocks,x_blocks)],axis=0)
    return y,X,names,len(grouped),dropped,blocks


def fit(records):
    y,X,names,nworlds,dropped,_=within_world_matrix(records)
    beta,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    if rank != X.shape[1]:
        raise ValueError(f"Effort-adjusted design matrix rank deficient: rank={rank}/{X.shape[1]}")
    return {"standardized_coefficients":{n:float(b) for n,b in zip(names,beta)},
            "design_rank":int(rank),"n_independent_worlds":nworlds,"n_run_records":len(y),
            "zero_within_world_variation_covariates_omitted":dropped}


def bootstrap_disagreement_coefficient(records, seed, n_boot=BOOTSTRAPS):
    y,X,names,nworlds,dropped,blocks=within_world_matrix(records)
    if len(blocks) < 2:
        raise ValueError("At least two world clusters are required")
    rng=np.random.default_rng(seed); estimates=[]
    disagreement_col=names.index("disagreement")
    for _ in range(n_boot):
        chosen=rng.integers(0,len(blocks),size=len(blocks))
        sample=blocks[chosen].reshape(-1,blocks.shape[-1])
        yy=sample[:,0]; xx=sample[:,1:]
        beta,_,rank,_=np.linalg.lstsq(xx,yy,rcond=None)
        if rank == xx.shape[1] and np.isfinite(beta[disagreement_col]):
            estimates.append(float(beta[disagreement_col]))
    if len(estimates) < int(.9*n_boot):
        raise RuntimeError(f"Too few valid cluster bootstrap draws: {len(estimates)}/{n_boot}")
    lo,hi=np.quantile(estimates,[.025,.975])
    return {"interval_95": [float(lo),float(hi)],"valid_draws":len(estimates),"requested_draws":n_boot,
            "zero_within_world_variation_covariates_omitted":dropped}

def main():
    manifest,candidates,policies=load_and_verify()
    # Reconstruct and store explicit deterministic search seeds for auditability.
    run_metrics=build_run_metrics(candidates,policies)
    grouped=defaultdict(list)
    for r in run_metrics:
        key=(r["depth"],r["reward_model"],r["exploration"]); grouped[key].append(r)
    condition_results=[]
    for i,(key,rows) in enumerate(sorted(grouped.items())):
        d,model,c=key
        result=fit(rows)
        ci=bootstrap_disagreement_coefficient(rows,BOOT_SEED+i*1009)
        result.update({"depth":d,"reward_model":model,"exploration":c,
                       "disagreement_coefficient_95pct_world_cluster_bootstrap":ci,
                       "mean_regret":float(np.mean([r["mean_four_candidate_regret"] for r in rows])),
                       "mean_disagreement":float(np.mean([r["leave_one_run_out_common_visited_disagreement"] for r in rows])),
                       "interpretation":"within-world association adjusted for measured search effort; observational and exploratory, not causal"})
        condition_results.append(result)
    seed_ledger=[]
    for r in run_metrics:
        model_index=MODELS.index(r["reward_model"])
        coefficient_index=GRID.index(r["exploration"])
        for leaf_index, leaf_key in enumerate((("0","LEFT"),("0","RIGHT"),("1","LEFT"),("1","RIGHT"))):
            seed=(1_444_000_000 + r["depth"]*10_000_000 + model_index*1_000_000
                  + r["world_index"]*10_000 + coefficient_index*1_000
                  + leaf_index*100 + r["replicate"])
            seed_ledger.append({"depth":r["depth"],"reward_model":r["reward_model"],
                                "world_index":r["world_index"],"exploration":r["exploration"],
                                "replicate":r["replicate"],"leaf_key":list(leaf_key),"search_seed":seed})
    seed_values=[x["search_seed"] for x in seed_ledger]
    if len(seed_values)!=len(set(seed_values)) or len(seed_values)!=len(candidates):
        raise ValueError("Seed ledger collision or record-count mismatch")
    seed_ledger_path=ROOT / "results/dev/uct_v6_44_seed_ledger.json"
    seed_ledger_path.write_text(json.dumps({"experiment":"uct_effort_adjusted_replication_v6_44",
                                            "seed_namespace":"v6.44; deterministic; fresh relative to v6.37-v6.40",
                                            "entries":seed_ledger},indent=2)+"\n")
    seed_ledger_hash=hashlib.sha256(seed_ledger_path.read_bytes()).hexdigest()
    coverage_summary={}
    for key,rows in grouped.items():
        coverage_summary[str(key)]={"mean_visited_state_fraction":float(np.mean([r["mean_visited_state_fraction"] for r in rows])),
                                    "world_run_groups_with_within_world_coverage_variation":int(sum(
                                        np.std([x["mean_visited_state_fraction"] for x in grouped[key] if x["world_index"]==w])>1e-12
                                        for w in {x["world_index"] for x in grouped[key]}))}
    out={
        "experiment":"uct_effort_adjusted_replication_v6_44",
        "classification":"fresh-seed development replication; 96 independent worlds per depth x reward-model stratum; not confirmatory",
        "checkpoint_manifest_sha256":hashlib.sha256((CHECKPOINT_ROOT/"manifest.json").read_bytes()).hexdigest(),
        "design":{"worlds_per_depth_reward_stratum":WORLDS,"depths":list(DEPTHS),"reward_models":list(MODELS),
                  "exploration_grid_frozen":list(GRID),"replicates_per_world_coefficient":REPLICATES,
                  "candidate_records":len(candidates),"policy_maps":len(policies),"run_level_records":len(run_metrics),
                  "total_checkpoint_units":len(manifest["completed_units"]),
                  "candidate_searches":len(candidates),"run_bundles":len(run_metrics),
                  "world_pairing":"same latent world seed across all three frozen exploration coefficients within each depth x reward-model stratum",
                  "effort_covariates":list(COVARIATES),
                  "additional_effort_diagnostics": ["tree_simulations", "visited_state_fraction"],
                  "coverage_summary":coverage_summary,
                  "seed_ledger_path":str(seed_ledger_path.relative_to(ROOT)),
                  "seed_ledger_sha256":seed_ledger_hash,
                  "disagreement":"for each run, leave-one-run-out policy mismatch against the other seven runs, averaged over common-visited states and four candidate leaves",
                  "world_control":"all outcomes and predictors demeaned within each world before standardized multiple regression",
                  "uncertainty":"2,000 nonparametric world-cluster bootstrap draws; all eight dependent run records retained within each sampled world"},
        "condition_results":condition_results,
        "run_level_records":run_metrics,
        "limitations":["development replication, not confirmatory","observational association; no causal interpretation",
                       "only measured effort covariates are controlled; unmeasured search-state factors may remain",
                       "cluster-bootstrap intervals are exploratory and not multiplicity-adjusted",
                       "wall-clock timing is hardware/runtime dependent","no algorithm superiority or posterior calibration claim"],
    }
    OUTPUT.write_text(json.dumps(out,indent=2)+"\n")
    # Mark the checkpoint manifest complete only after every unit hash and aggregate count passed.
    manifest["status"]="all_units_verified_aggregate_analysis_completed"
    manifest["aggregate_output"] = str(OUTPUT.relative_to(ROOT))
    (CHECKPOINT_ROOT/"manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"condition_results":condition_results,"candidate_records":len(candidates),
                      "policy_maps":len(policies),"run_level_records":len(run_metrics),
                      "output_bytes":OUTPUT.stat().st_size},indent=2))

if __name__=="__main__": main()
