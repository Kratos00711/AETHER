"""P9 E7 confirmatory sensitivity and ablation synthesis plus M-grid rerun."""
from __future__ import annotations
import hashlib, json, os, platform, sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from triage.envs.arena_n import ArenaState, PAYOFF, player_policy_distribution
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.triage_policy import route_think


def _seed(root:int, policy_i:int, rep:int)->int:
    return int(np.random.SeedSequence([root,policy_i,rep]).generate_state(1)[0])


def _model(policy:str, seed:int, samples:int=16)->DirichletOpponentModel:
    rng=np.random.default_rng(seed); model=DirichletOpponentModel(); state=ArenaState()
    for a in range(6):
        p=np.asarray(player_policy_distribution(policy,state,a),dtype=float)
        for b in rng.choice(5,size=samples,p=p): model.update(a,int(b))
    return model


def run(config_path:str="configs/phase9/e7_ablations.json")->dict:
    cfg=json.loads((ROOT/config_path).read_text(encoding="utf-8"))
    policies=list(cfg["heldout_test_policies"]); ms=list(cfg["posterior_models"])
    payoff=np.asarray(PAYOFF,dtype=float); payoff_range=float(payoff.max()-payoff.min())
    rows=[]
    for pi,policy in enumerate(policies):
        state=ArenaState()
        qtrue=np.asarray([np.dot(payoff[a],player_policy_distribution(policy,state,a)) for a in range(6)])
        for rep in range(int(cfg["replicates_per_policy"])):
            for mi,m in enumerate(ms):
                seed=_seed(int(cfg["seed_root"]),pi,rep)
                model=_model(policy,seed+17,int(cfg["pilot_samples_per_context"]))
                result=route_think(model,legal_actions=tuple(range(6)),mode="budget_constrained",
                    lambda_c=0.0,simulation_budget=int(cfg["simulation_budget"]),
                    batch_size=int(cfg["batch_size"]),min_batches=1,seed=seed,
                    n_models=int(m),kg_mc_samples=int(cfg["kg_mc_samples"]))
                regret=max(0.0,float(qtrue.max()-qtrue[result.action]))/payoff_range
                rows.append({"policy":policy,"replicate":rep,"posterior_models":int(m),
                    "seed":seed,"action":int(result.action),"normalized_regret":regret,
                    "simulations":int(result.simulations),"route_reason":result.reason,
                    "crr":float(result.crr),"evpi":float(result.evpi),
                    "computational_regret":float(result.computational_regret)})
    summaries={}
    for m in ms:
        sub=[r for r in rows if r["posterior_models"]==m]
        summaries[str(m)]={"n":len(sub),"mean_normalized_regret":float(np.mean([r["normalized_regret"] for r in sub])),
            "mean_simulations":float(np.mean([r["simulations"] for r in sub])),
            "mean_crr":float(np.mean([r["crr"] for r in sub])),
            "mean_evpi":float(np.mean([r["evpi"] for r in sub]))}
    return {"run_id":cfg["run_id"],"phase":"P9-E7","commit_hash":os.environ.get("AETHER_GIT_COMMIT"),"seed_role":str(cfg.get("seed_role", "development_only")),
        "master_plan_sha256":cfg["master_plan_sha256"],"config_path":config_path,
        "config_sha256":hashlib.sha256((ROOT/config_path).read_bytes()).hexdigest(),
        "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in cfg["source_files"]},
        "python":platform.python_version(),"design":cfg,"posterior_model_sensitivity":summaries,
        "posterior_model_sensitivity_records":rows,
        "ablation_evidence_map":{
            "split_sample_and_common_random_numbers":"P9-E1: split-sample and nested MC identity is explicitly reported; CRN-on/off measured.",
            "without_decomposition":"P9-E2: P4 THINK compared with B5 KG-only and B6 entropy threshold.",
            "without_probe":"P9-E4: THINK-ACT vs THINK-PROBE-ACT on T1 and Arena-N.",
            "without_global_allocation":"P9-E3: global heap compared with equal split, round robin, entropy proportional and per-agent adaptive.",
            "forgetting_lambda":"P9-E6: no forgetting vs 0.90/0.97/0.99; BOCPD and privileged reset included.",
            "h_eff":"P9-E4: H_eff scales 0, 0.5, 1, 2, 4.",
            "context_misspecification":"P9-E5: context aliasing and policy shifts across held-out regimes.",
            "posterior_sample_count":"This E7 M-grid study: M in {4,8,16,32,64}."},
        "interpretation":"The M-grid is confirmatory for the frozen test-only policy set. Cross-experiment ablation links refer to the corresponding preregistered P9 results and must be interpreted at their stated experimental unit; they are not pooled into one omnibus effect."}


def main()->None:
    result=run(); out=ROOT/"results/phase9/E7_ABLATION_CONFIRMATORY_RESULTS.json"
    out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="posterior_model_sensitivity_records"},indent=2))
if __name__=="__main__": main()
