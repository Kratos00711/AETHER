"""v6.47: Oracle-grounded action-quality audit of UCT policy disagreement.

Reopens and verifies every v6.44 checkpoint. Derives optimal continuation actions
from each latent world's arm means using exact dynamic programming. Computes
visited-state oracle action mismatch and an occupancy-weighted Bellman regret
identity. No new search runs or tuning are performed.
"""
from __future__ import annotations
import hashlib, json
from collections import defaultdict
from pathlib import Path
import numpy as np
from aether_v6.bandit_tree import BanditTreeConfig, sample_bandit_tree

ROOT=Path(__file__).resolve().parents[1]
CP=ROOT/"results/dev/uct_v6_44_checkpoints"
OUT=ROOT/"results/dev/uct_oracle_action_quality_v6_47.json"
BOOT=2000
SEED=6472026
GRID=(0.5,float(np.sqrt(2.0)),2.0)
MODELS=("correlated_gaussian","uncorrelated_uniform")
DEPTHS=(3,4)
WORLDS=96
REPS=8


def cfg(depth, model):
    if model=="correlated_gaussian":
        return BanditTreeConfig(depth=depth,reward_model=model,
            correlated_observation_noise_variance=0.1,rbf_length_scale=1.0)
    return BanditTreeConfig(depth=depth,reward_model=model,uncorrelated_low=0.45,
        uncorrelated_high=0.55,uncorrelated_observation_noise_variance=0.01)


def world_seed(depth,model,world):
    mi=MODELS.index(model)
    return 144_400_000+depth*100_000+mi*10_000+world


def exact_oracle(env):
    p=env.config.correct_transition_probability
    D=env.config.depth
    memo={}
    def v(s):
        if len(s)==D: return float(env.arm_means[int(s,2)])
        if s not in memo:
            memo[s]=max(q(s,"LEFT"),q(s,"RIGHT"))
        return memo[s]
    def q(s,a):
        bit="0" if a=="LEFT" else "1"
        other="1" if bit=="0" else "0"
        return p*v(s+bit)+(1-p)*v(s+other)
    policy={}
    gaps={}
    for d in range(D):
        for i in range(2**d):
            s=format(i,f"0{d}b") if d else ""
            ql,qr=q(s,"LEFT"),q(s,"RIGHT")
            policy[s]="LEFT" if ql>=qr else "RIGHT"
            gaps[s]=max(ql,qr)-min(ql,qr)
    return policy,gaps,v,q


def occupancy_and_quality(env,leaf,policy,oracle,gaps,visited_keys):
    prefix,first=leaf; p=env.config.correct_transition_probability
    bit="0" if first=="LEFT" else "1"; other="1" if bit=="0" else "0"
    mass=defaultdict(float); mass[prefix+bit]+=p; mass[prefix+other]+=1-p
    # Propagate policy-induced state visitation probabilities through the subtree.
    for depth in range(len(prefix)+1,env.config.depth):
        states=[s for s in list(mass) if len(s)==depth]
        for s in states:
            a=policy.get(s)
            if a not in ("LEFT","RIGHT"):
                raise ValueError(f"Missing policy action at reachable state {s}")
            b="0" if a=="LEFT" else "1"; ob="1" if b=="0" else "0"
            m=mass[s]
            mass[s+b]+=m*p; mass[s+ob]+=m*(1-p)
    reachable=[s for s in mass if len(s)<env.config.depth and len(s)>len(prefix)]
    mismatch={s:int(policy[s]!=oracle[s]) for s in reachable}
    visited_reachable=[s for s in reachable if s in set(visited_keys)]
    weighted_mismatch=sum(mass[s]*mismatch[s] for s in reachable)
    weighted_visited_mismatch=sum(mass[s]*mismatch[s] for s in visited_reachable)
    weighted_gap=sum(mass[s]*(gaps[s] if mismatch[s] else 0.0) for s in reachable)
    # The occupancy-weighted local Bellman gaps must telescope to exact policy regret.
    total_mass=sum(mass[s] for s in reachable)
    return {"reachable_internal_states":len(reachable),
            "visited_state_oracle_mismatch_fraction":float(np.mean([mismatch[s] for s in visited_reachable])) if visited_reachable else 0.0,
            "all_reachable_state_oracle_mismatch_fraction":float(np.mean([mismatch[s] for s in reachable])) if reachable else 0.0,
            "occupancy_weighted_oracle_mismatch_mass":float(weighted_mismatch),
            "visited_occupancy_weighted_oracle_mismatch_mass":float(weighted_visited_mismatch),
            "occupancy_weighted_bellman_gap_regret":float(weighted_gap),
            "reachable_state_occupancy_mass":float(total_mass),
            "state_mismatch":mismatch,"state_occupancy":dict(mass)}


def verify_and_load():
    m=json.loads((CP/"manifest.json").read_text())
    if len(m.get("completed_units",{}))!=1152 or m.get("expected_units")!=1152:
        raise ValueError("v6.44 checkpoint manifest incomplete")
    candidates=[]; policies=[]
    for uid,e in sorted(m["completed_units"].items()):
        p=CP/e["path"]
        raw=p.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=e["sha256"]: raise ValueError(f"hash mismatch {uid}")
        u=json.loads(raw)
        if not u.get("completed") or u.get("unit_id")!=uid: raise ValueError(f"invalid unit {uid}")
        if len(u["candidate_records"])!=32 or len(u["policy_map_records"])!=32: raise ValueError(f"record count {uid}")
        candidates.extend(u["candidate_records"]); policies.extend(u["policy_map_records"])
    if len(candidates)!=36864 or len(policies)!=36864: raise ValueError("aggregate count mismatch")
    return m,candidates,policies


def build_records(candidates,policies):
    cg=defaultdict(list); pg=defaultdict(dict)
    for r in candidates: cg[(r["depth"],r["reward_model"],r["world_index"],r["exploration"],r["replicate"])].append(r)
    for r in policies: pg[(r["depth"],r["reward_model"],r["world_index"],r["exploration"],tuple(r["leaf_key"]))][r["replicate"]]=r
    out=[]; max_identity_err=0.0; mismatch_total=0
    env_cache={}
    for key,rows in cg.items():
        d,model,w,c,rep=key
        mi=MODELS.index(model)
        ek=(d,model,w)
        if ek not in env_cache:
            env=sample_bandit_tree(cfg(d,model),world_seed(d,model,w))
            oracle,gaps,_,_=exact_oracle(env)
            env_cache[ek]=(env,oracle,gaps)
        env,oracle,gaps=env_cache[ek]
        if len(rows)!=4: raise ValueError(f"candidate rows {key}")
        mismatch_fracs=[]; all_mismatch_fracs=[]; mismatch_masses=[]; visited_mismatch_masses=[]; decomposed=[]; regret=[]; disagreement=[]; nodes=[]; wall=[]; coverage=[]
        for r in rows:
            leaf=tuple(r["leaf_key"]); pr=pg[(d,model,w,c,leaf)]
            if set(pr)!=set(range(REPS)): raise ValueError("missing peer policies")
            mine=pr[rep]; pol=mine["policy"]
            qual=occupancy_and_quality(env,leaf,pol,oracle,gaps,mine["visited_state_keys"])
            err=abs(qual["occupancy_weighted_bellman_gap_regret"]-float(r["policy_regret"]))
            max_identity_err=max(max_identity_err,err)
            mismatch_total+=sum(qual["state_mismatch"].values())
            mismatch_fracs.append(qual["visited_state_oracle_mismatch_fraction"])
            all_mismatch_fracs.append(qual["all_reachable_state_oracle_mismatch_fraction"])
            visited_mismatch_masses.append(qual["visited_occupancy_weighted_oracle_mismatch_mass"])
            mismatch_masses.append(qual["occupancy_weighted_oracle_mismatch_mass"])
            decomposed.append(qual["occupancy_weighted_bellman_gap_regret"])
            regret.append(float(r["policy_regret"]))
            peers=[]
            mine_vis=set(mine["visited_state_keys"])
            for j,other in pr.items():
                if j==rep: continue
                common=mine_vis & set(other["visited_state_keys"])
                if common:
                    peers.append(sum(pol[s]!=other["policy"][s] for s in common)/len(common))
            if not peers: raise ValueError("no peer disagreement support")
            disagreement.append(float(np.mean(peers)))
            nodes.append(float(r["tree_nodes_total"])); wall.append(float(r["search_wall_seconds"]))
            coverage.append(float(r["visited_state_fraction"]))
        if abs(float(np.mean(regret))-float(np.mean(decomposed)))>1e-10:
            raise ValueError(f"Bellman decomposition failed {key}")
        out.append({"depth":d,"reward_model":model,"world_index":w,"exploration":c,"replicate":rep,
          "mean_four_candidate_regret":float(np.mean(regret)),
          "mean_peer_disagreement":float(np.mean(disagreement)),
          "mean_oracle_action_mismatch_fraction":float(np.mean(mismatch_fracs)),
          "mean_all_reachable_oracle_mismatch_fraction":float(np.mean(all_mismatch_fracs)),
          "mean_occupancy_weighted_oracle_mismatch_mass":float(np.mean(mismatch_masses)),
          "mean_visited_occupancy_weighted_oracle_mismatch_mass":float(np.mean(visited_mismatch_masses)),
          "mean_bellman_gap_regret":float(np.mean(decomposed)),
          "tree_nodes_total":float(np.mean(nodes)),"search_wall_seconds":float(np.mean(wall)),
          "mean_visited_state_fraction":float(np.mean(coverage))})
    return out,max_identity_err,mismatch_total


def within_world_regression(rows,outcome,include_disagreement=True,primary_predictor=None):
    grouped=defaultdict(list)
    for r in rows: grouped[r["world_index"]].append(r)
    primary=(primary_predictor or ("peer_disagreement" if include_disagreement else None))
    names=(([primary] if primary else [])+["tree_nodes_total","search_wall_seconds"])
    raw_blocks=[]; y_blocks=[]; x_blocks=[]
    for w,rr in sorted(grouped.items()):
        if len(rr)!=REPS: raise ValueError(f"world {w} run count {len(rr)}")
        y=np.array([x[outcome] for x in rr],float); y-=y.mean()
        cols=[]
        for n in names:
            z=np.array([x["mean_peer_disagreement"] if n=="peer_disagreement" else (x["mean_oracle_action_mismatch_fraction"] if n=="oracle_action_mismatch" else x[n]) for x in rr],float)
            z-=z.mean(); cols.append(z)
        X=np.column_stack(cols)
        y_blocks.append(y); x_blocks.append(X)
    Xraw=np.concatenate(x_blocks); y=np.concatenate(y_blocks)
    scales=Xraw.std(axis=0,ddof=0); active=np.flatnonzero(scales>1e-12)
    if len(active)==0: raise ValueError("no within-world predictor variation")
    active_names=[names[i] for i in active]
    X=Xraw[:,active]/scales[active]
    beta,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    if rank!=X.shape[1]: raise ValueError(f"rank deficient {rank}/{X.shape[1]}")
    blocks=np.stack([np.column_stack([yb,xb[:,active]/scales[active]]) for yb,xb in zip(y_blocks,x_blocks)])
    rng=np.random.default_rng(SEED+(1 if outcome=="mean_oracle_action_mismatch_fraction" else 2))
    vals=[]
    for _ in range(BOOT):
        sel=rng.integers(0,len(blocks),size=len(blocks)); z=blocks[sel].reshape(-1,blocks.shape[-1])
        yy=z[:,0]; xx=z[:,1:]
        bb,_,rk,_=np.linalg.lstsq(xx,yy,rcond=None)
        if rk==xx.shape[1] and np.all(np.isfinite(bb)): vals.append(bb)
    if len(vals)<.9*BOOT: raise RuntimeError("too many singular bootstrap samples")
    vals=np.asarray(vals); intervals=np.quantile(vals,[.025,.975],axis=0)
    return {"standardized_coefficients":{n:float(v) for n,v in zip(active_names,beta)},
      "coefficient_intervals":{n:[float(intervals[0,i]),float(intervals[1,i])] for i,n in enumerate(active_names)},
      "valid_bootstrap_draws":len(vals),"n_worlds":len(blocks),"n_runs":len(y),
      "covariate_order":active_names,"omitted_zero_within_world_variation":[n for i,n in enumerate(names) if i not in active]}

def corr_within_world(rows,x,y):
    grouped=defaultdict(list)
    for r in rows: grouped[r["world_index"]].append(r)
    xx=[]; yy=[]
    for rr in grouped.values():
        a=np.array([r[x] for r in rr]); b=np.array([r[y] for r in rr])
        xx.extend(a-a.mean()); yy.extend(b-b.mean())
    return float(np.corrcoef(xx,yy)[0,1])


def main():
    manifest,candidates,policies=verify_and_load()
    records,maxerr,mismatch_total=build_records(candidates,policies)
    groups=defaultdict(list)
    for r in records: groups[(r["depth"],r["reward_model"],r["exploration"])].append(r)
    results=[]
    for key,rows in sorted(groups.items()):
        d,m,c=key
        # First coefficient: peer disagreement predicting oracle-grounded action mismatch.
        mismatch_model=within_world_regression(rows,"mean_oracle_action_mismatch_fraction")
        # Second: oracle mismatch predicting exact policy regret; independent truth labels anchor actions.
        regret_model=within_world_regression(rows,"mean_four_candidate_regret",include_disagreement=False,primary_predictor="oracle_action_mismatch")
        results.append({"depth":d,"reward_model":m,"exploration":c,
          "mean_regret":float(np.mean([r["mean_four_candidate_regret"] for r in rows])),
          "mean_oracle_action_mismatch_fraction":float(np.mean([r["mean_oracle_action_mismatch_fraction"] for r in rows])),
          "mean_all_reachable_oracle_mismatch_fraction":float(np.mean([r["mean_all_reachable_oracle_mismatch_fraction"] for r in rows])),
          "mean_occupancy_weighted_oracle_mismatch_mass":float(np.mean([r["mean_occupancy_weighted_oracle_mismatch_mass"] for r in rows])),
          "within_world_corr_disagreement_vs_oracle_mismatch":corr_within_world(rows,"mean_peer_disagreement","mean_oracle_action_mismatch_fraction"),
          "disagreement_predicting_oracle_mismatch":mismatch_model,
          "oracle_mismatch_predicting_regret":regret_model,
          "interpretation":"oracle labels derive from latent environment arm means; association remains observational and policy-map-derived"})
    out={"experiment":"uct_oracle_action_quality_audit_v6_47",
      "classification":"secondary deterministic reanalysis of verified v6.44 fresh-seed development experiment; no new search runs",
      "source_checkpoint_manifest_sha256":hashlib.sha256((CP/"manifest.json").read_bytes()).hexdigest(),
      "design":{"worlds_per_depth_reward_stratum":WORLDS,"replicates_per_world_coefficient":REPS,
        "exploration_grid_frozen":list(GRID),"candidate_records_verified":len(candidates),"policy_maps_verified":len(policies),
        "run_level_records":len(records),"oracle":"exact dynamic programming on each latent environment's arm means",
        "primary_outcome":"fraction of UCT-visited reachable continuation states where the extracted action differs from exact oracle-optimal action",
        "secondary_outcome":"occupancy-weighted mass of oracle-suboptimal decisions under the extracted policy; reports visited-only and all-state forms",
        "identity_check":"occupancy-weighted local Bellman action gaps equal exact frozen-policy regret"},
      "validation":{"max_abs_bellman_decomposition_error":maxerr,"mismatch_state_decisions_count":mismatch_total,
        "all_checkpoint_hashes_verified":True,"checkpoint_units":len(manifest["completed_units"])},
      "condition_results":results,
      "limitations":["reanalysis, not independent replication","oracle action labels use latent environment truth unavailable to deployable algorithms","action mismatch and regret both depend on extracted policy; this is not an independent outcome in a causal sense","run-level peer disagreement remains a function of the same policy maps","cluster bootstrap intervals exploratory and unadjusted across 12 cells","no causal or superiority claim","full integrated suite not verified"]}
    OUT.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps({"validation":out["validation"],"condition_results":[{"depth":r["depth"],"model":r["reward_model"],"c":r["exploration"],"mean_mismatch":r["mean_oracle_action_mismatch_fraction"],"corr":r["within_world_corr_disagreement_vs_oracle_mismatch"],"mismatch_beta":r["disagreement_predicting_oracle_mismatch"]["standardized_coefficients"].get("peer_disagreement"),"regret_beta":r["oracle_mismatch_predicting_regret"]["standardized_coefficients"].get("oracle_action_mismatch")} for r in results]},indent=2))

if __name__=="__main__": main()
