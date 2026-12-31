"""P9 E4 confirmatory PROBE study: exact T1 and held-out Arena-N policies."""
from __future__ import annotations
import hashlib, json, os, platform, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))
from aether.envs.t1_repeated_game import T1Config
from scripts.run_phase6_probe import run_episode, paired_bootstrap_ci
from scripts.run_phase6_scientific_validation import (
    pilot_context_frequencies, run_arena_episode, cluster_ci,
    b8_oracle_calibration,
)
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.arena_probe import probe_arena_n
from aether.planners.ids import select_ids_action


def _seed(root: int, *parts: int) -> int:
    return int(np.random.SeedSequence([root, *parts]).generate_state(1)[0])


def run(config_path: str = "configs/phase9/e4_probe.json") -> dict:
    cfg = json.loads((ROOT/config_path).read_text(encoding="utf-8"))
    t1_cfg = T1Config(horizon=int(cfg["t1_horizon"]), prior=tuple(cfg["t1_prior"]))
    n = int(cfg["t1_episodes"])
    inputs = []
    t1_seed_manifest = []
    for ep in range(n):
        child = np.random.SeedSequence([int(cfg["t1_seed_root"]), ep])
        model_child, env_child, policy_child = child.spawn(3)
        mrng = np.random.default_rng(model_child)
        erng = np.random.default_rng(env_child)
        theta = np.stack([mrng.dirichlet(t1_cfg.prior) for _ in range(3)])
        uniforms = erng.random(t1_cfg.horizon)
        episode_seed = int(np.random.default_rng(policy_child).integers(0,2**31-1))
        inputs.append((theta, uniforms, episode_seed))
        t1_seed_manifest.append({"episode": ep, "model_spawn_key": list(model_child.spawn_key),
            "environment_spawn_key": list(env_child.spawn_key), "policy_spawn_key": list(policy_child.spawn_key),
            "episode_policy_seed": episode_seed})
    exact_returns = np.asarray([run_episode("exact_dp", t1_cfg, theta, uniforms, seed=seed)[0]
                                for theta,uniforms,seed in inputs], dtype=float)
    methods = {"act_posterior_mean": [], "B8_bamcp": []}
    for method_i, method in enumerate(methods):
        for ep,(theta,uniforms,seed) in enumerate(inputs):
            ret = run_episode(method, t1_cfg, theta, uniforms,
                bamcp_simulations=int(cfg["bamcp_simulations"]),
                bamcp_exploration=float(cfg["bamcp_exploration"]),
                seed=_seed(int(cfg["t1_seed_root"]),ep,10+method_i))[0]
            methods[method].append(ret)
    methods = {k:np.asarray(v,dtype=float) for k,v in methods.items()}
    ids_returns=[]
    ids_action_logs=[]
    for theta,uniforms,_ in inputs:
        counts=np.zeros(9,dtype=np.int64)
        total=0.0; actions=[]
        for t in range(t1_cfg.horizon):
            decision=select_ids_action(t1_cfg,counts)
            action=decision.action
            response=min(int(np.searchsorted(np.cumsum(theta[action]),uniforms[t],side="right")),2)
            total += float(t1_cfg.payoff[action][response])
            counts[action*3+response] += 1
            actions.append(action)
        ids_returns.append(total); ids_action_logs.append(actions)
    ids_returns=np.asarray(ids_returns,dtype=float)
    scales = [float(x) for x in cfg["h_eff_scales"]]
    probe_rows = {}
    for si,scale in enumerate(scales):
        returns=[]; route_count=decision_count=0; fallbacks=0; ess=[]
        for ep,(theta,uniforms,seed) in enumerate(inputs):
            ret,routes,_,_,fallback_count,ess_values = run_episode("probe",t1_cfg,theta,uniforms,
                h_eff_scale=scale, probe_models=int(cfg["probe_models"]),
                context_frequencies=tuple(cfg["context_frequencies"]),
                seed=_seed(int(cfg["t1_seed_root"]),ep,100+si))
            returns.append(ret); route_count += sum(x=="PROBE" for x in routes)
            decision_count += len(routes); fallbacks += fallback_count; ess.extend(ess_values)
        returns=np.asarray(returns,dtype=float)
        regret=exact_returns-returns
        probe_rows[str(scale)]={"mean_return":float(returns.mean()),
            "mean_regret_vs_exact_raw":float(regret.mean()),
            "mean_regret_vs_exact_normalized":float(regret.mean()/2.0),
            "paired_regret_ci_raw":paired_bootstrap_ci(regret,int(cfg["t1_seed_root"])+300+si),
            "paired_regret_ci_normalized":[x/2.0 for x in paired_bootstrap_ci(regret,int(cfg["t1_seed_root"])+300+si)],
            "probe_rate":route_count/max(1,decision_count),"probe_decisions":route_count,
            "total_decisions":decision_count,"ess_fallback_resamples":fallbacks,
            "mean_ess":float(np.mean(ess)) if ess else None}
    act_regret=exact_returns-methods["act_posterior_mean"]
    ids_regret=exact_returns-ids_returns
    canonical_probe_regret=exact_returns-np.asarray([
        run_episode("probe",t1_cfg,theta,uniforms,h_eff_scale=1.0,
            probe_models=int(cfg["probe_models"]),context_frequencies=tuple(cfg["context_frequencies"]),
            seed=_seed(int(cfg["t1_seed_root"]),ep,999))[0]
        for ep,(theta,uniforms,_) in enumerate(inputs)],dtype=float)
    probe_minus_act=canonical_probe_regret-act_regret
    probe_act_ci=paired_bootstrap_ci(probe_minus_act,int(cfg["t1_seed_root"])+707)
    canonical_probe_exact_ci = paired_bootstrap_ci(canonical_probe_regret, int(cfg["t1_seed_root"])+708)
    t1 = {"n_episodes":n,"exact_dp_mean_return":float(exact_returns.mean()),
        "act_posterior_mean": {"mean_return":float(methods["act_posterior_mean"].mean()),
            "mean_regret_vs_exact_normalized":float(act_regret.mean()/2.0),
            "paired_regret_ci_normalized":[x/2 for x in paired_bootstrap_ci(act_regret,int(cfg["t1_seed_root"])+701)]},
        "B8_bamcp":{"mean_return":float(methods["B8_bamcp"].mean()),
            "mean_regret_vs_exact_normalized":float((exact_returns-methods["B8_bamcp"]).mean()/2.0),
            "paired_regret_ci_normalized":[x/2 for x in paired_bootstrap_ci(exact_returns-methods["B8_bamcp"],int(cfg["t1_seed_root"])+702)]},
        "IDS_one_step":{"mean_return":float(ids_returns.mean()),
            "mean_regret_vs_exact_normalized":float(ids_regret.mean()/2.0),
            "paired_regret_ci_normalized":[x/2 for x in paired_bootstrap_ci(ids_regret,int(cfg["t1_seed_root"])+703)],
            "action_logs":ids_action_logs},
        "probe_sensitivity":probe_rows,
        "canonical_probe_vs_act":{"mean_paired_probe_minus_act_regret_normalized":float(probe_minus_act.mean()/2.0),
            "paired_ci95_normalized":[x/2 for x in probe_act_ci],
            "probe_better_if_upper_ci_below_zero":bool(probe_act_ci[1] < 0),
            "probe_minus_ids_regret_normalized":float((canonical_probe_regret-ids_regret).mean()/2.0),
            "probe_minus_ids_ci95_normalized":[x/2 for x in paired_bootstrap_ci(canonical_probe_regret-ids_regret,int(cfg["t1_seed_root"])+709)],
            "epsilon_normalized":float(cfg["epsilon_normalized"]),
            "mean_regret_vs_exact_normalized":float(canonical_probe_regret.mean()/2.0),
            "paired_regret_ci_vs_exact_normalized":[x/2 for x in canonical_probe_exact_ci],
            "within_epsilon_of_exact":bool(canonical_probe_exact_ci[1]/2.0 <= float(cfg["epsilon_normalized"]))}}
    # Arena-N P6 integration, using pilot sessions disjoint from evaluation episodes.
    policies=list(cfg["arena_policies"])
    arena_cfg=dict(cfg["arena_config"])
    context=pilot_context_frequencies(policies,int(cfg["calibration_episodes_per_policy"]),
        int(cfg["arena_calibration_seed_root"]),arena_cfg)
    context["note"] = "Independent P8-frozen calibration sessions on the test-only policy group; disjoint from evaluation episodes."
    arena_pairs=[]; act_arms=[]; probe_arms=[]
    arena_seeds=[]
    for ep in range(int(cfg["arena_evaluation_episodes"])):
        seed=_seed(int(cfg["arena_evaluation_seed_root"]),ep)
        agent_seeds=[_seed(seed,i) for i in range(len(policies))]
        act=run_arena_episode(policies,agent_seeds,use_probe=False,cfg=arena_cfg,
            context_frequencies=context["per_policy_frequencies"],scheduler_seed=seed+1)
        probe=run_arena_episode(policies,agent_seeds,use_probe=True,cfg=arena_cfg,
            context_frequencies=context["per_policy_frequencies"],scheduler_seed=seed+1)
        act_arms.append(act); probe_arms.append(probe); arena_seeds.append(seed)
        arena_pairs.append({"episode":ep,"seed":seed,"probe_minus_act_total_reward":probe["total_reward"]-act["total_reward"],
            "probe_minus_act_reward_per_event":probe["mean_reward_per_event"]-act["mean_reward_per_event"],
            "probe_minus_act_reward_per_served_decision":probe["mean_reward_per_served_decision"]-act["mean_reward_per_served_decision"]})
    d_total=np.asarray([r["probe_minus_act_total_reward"] for r in arena_pairs])
    d_event=np.asarray([r["probe_minus_act_reward_per_event"] for r in arena_pairs])
    d_served=np.asarray([r["probe_minus_act_reward_per_served_decision"] for r in arena_pairs])
    arena={"episodes":len(arena_pairs),"policies":policies,
        "paired_probe_minus_act_total_reward_mean":float(d_total.mean()),
        "paired_probe_minus_act_total_reward_ci95":cluster_ci(d_total,int(cfg["arena_evaluation_seed_root"])+11,int(cfg["bootstrap_replicates"])),
        "paired_reward_per_event_difference_mean":float(d_event.mean()),
        "paired_reward_per_event_ci95":cluster_ci(d_event,int(cfg["arena_evaluation_seed_root"])+12,int(cfg["bootstrap_replicates"])),
        "paired_reward_per_served_decision_difference_mean":float(d_served.mean()),
        "paired_reward_per_served_decision_ci95":cluster_ci(d_served,int(cfg["arena_evaluation_seed_root"])+13,int(cfg["bootstrap_replicates"])),
        "act_deadline_miss_rate":sum(x["deadline_misses"] for x in act_arms)/max(1,sum(x["deadline_misses"]+x["served_decisions"] for x in act_arms)),
        "probe_deadline_miss_rate":sum(x["deadline_misses"] for x in probe_arms)/max(1,sum(x["deadline_misses"]+x["served_decisions"] for x in probe_arms)),
        "probe_route_rate":sum(x["probe_routes"] for x in probe_arms)/max(1,sum(x["served_decisions"] for x in probe_arms)),
        "probe_think_simulations":sum(x["think_simulations"] for x in probe_arms),
        "act_think_simulations":sum(x["think_simulations"] for x in act_arms),
        "posterior_model_draws":sum(x["posterior_model_draws"] for x in probe_arms),
        "probe_allocation_p95_ns_mean":float(np.mean([x["allocation_wall_clock_ns_p95"] for x in probe_arms])),
        "act_allocation_p95_ns_mean":float(np.mean([x["allocation_wall_clock_ns_p95"] for x in act_arms])),
        "paired_episode_records":arena_pairs}
    b8=b8_oracle_calibration(arena_cfg,int(cfg["arena_evaluation_seed_root"])+4_000_001)
    ess_model=DirichletOpponentModel(prior=(0.01,)*5)
    ess=probe_arena_n(ess_model,remaining_reuse_decisions=6,n_models=128,seed=int(cfg["ess_stress_seed"]))
    ess_result={"fallback_resamples":ess.fallback_resamples,"posterior_model_draws":ess.posterior_model_draws,
        "expected_draws":6*128*(1+ess.fallback_resamples),"minimum_ess":float(min(min(v.ess_by_response) for v in ess.probe_values))}
    return {"run_id":cfg["run_id"],"phase":"P9-E4","commit_hash":os.environ.get("AETHER_GIT_COMMIT"),"seed_role":str(cfg.get("seed_role", "development_only")),
        "master_plan_sha256":cfg["master_plan_sha256"],"config_path":config_path,
        "config_sha256":hashlib.sha256((ROOT/config_path).read_bytes()).hexdigest(),
        "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in cfg["source_files"]},
        "python":platform.python_version(),"design":cfg,"t1_seed_manifest":t1_seed_manifest,
        "t1_probe_validation":t1,"arena_n_seed_manifest":{"calibration_seed_root":cfg["arena_calibration_seed_root"],"evaluation_seeds":arena_seeds},
        "arena_n_probe_validation":arena,"b8_exact_dp_calibration":b8,"ess_stress":ess_result,
        "interpretation":"T1 regret is compared against the exact DP for the approved contextual-Dirichlet model. Arena-N is a synthetic testbed. PROBE superiority is not assumed; all intervals and negative findings are reported."}


def main() -> None:
    result=run()
    out=ROOT/"results/phase9/E4_PROBE_CONFIRMATORY_RESULTS.json"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k not in ("t1_seed_manifest","arena_n_seed_manifest")},indent=2))

if __name__=="__main__": main()
