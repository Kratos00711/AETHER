"""Create the P8 frozen preregistration and disjoint confirmatory seed manifest.

Run once after the P9 code/config dry-runs pass and before any confirmatory run.
The script refuses to overwrite an existing frozen manifest.
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
import numpy as np
import yaml
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"src"))
from triage.experiments.run_phase5_allocator_validation import _scenario_sequence, _seed_value
from scripts.run_phase9_e5_predictive_index import _regime_grid
from scripts.run_phase9_e2_think import METHODS

MASTER_SHA="c87ccd47477780c52edd32743353b5bfef6605b5ff6a04ac49ef70dbf0a3e9e6"

def sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest()
def seed(root:int,*parts:int)->int: return int(np.random.SeedSequence([root,*parts]).generate_state(1)[0])

def load_yaml(rel:str)->dict: return yaml.safe_load((ROOT/rel).read_text(encoding="utf-8"))
def load_json(rel:str)->dict: return json.loads((ROOT/rel).read_text(encoding="utf-8"))

def main()->None:
    manifest_path=ROOT/"prereg/seed_manifest_test.json"
    if manifest_path.exists(): raise SystemExit("Refusing to overwrite existing P8 test seed manifest")
    if sha(ROOT/"source/TRIAGE_Master_Plan_v1.md")!=MASTER_SHA:
        raise SystemExit("Frozen master plan checksum mismatch")
    if any((ROOT/"results/phase9").glob("*.json")):
        raise SystemExit("P9 result JSON exists; P8 freeze must precede confirmatory runs")
    e1=load_yaml("configs/phase9/e1_estimators.yaml")
    e2=load_yaml("configs/phase9/e2_think.yaml")
    e4=load_json("configs/phase9/e4_probe.json")
    e5=load_json("configs/phase9/e5_predictive_index.json")
    e6=load_json("configs/phase9/e6_shift.json")
    e7=load_json("configs/phase9/e7_ablations.json")
    experiments={}
    # E1: common posterior-sample seed across rollout budgets and CRN arms.
    e1_rows=[]
    for mi,m in enumerate(e1["posterior_models"]):
        for rep in range(e1["replicates_per_cell"]):
            s=seed(e1["seed_root"],mi,rep)
            e1_rows.append({"M":m,"replicate":rep,"shared_seed_across_rollouts_and_crn_arms":s})
    experiments["E1"]={"posterior_sample_seeds":e1_rows,
        "reference_seed":e1["reference_seed"],"reference_samples":e1["reference_samples"]}
    # E2: common environment seed per held-out policy/replicate, independent method streams.
    e2_rows=[]
    for pi,policy in enumerate(e2["heldout_test_policies"]):
        for rep in range(e2["episodes_per_policy"]):
            env=seed(e2["seed_root"],pi,rep)
            method_seeds={m:[seed(e2["seed_root"],pi,rep,mi*1000+d+1)
                for d in range(e2["max_decisions"])] for mi,m in enumerate(METHODS)}
            e2_rows.append({"policy":policy,"replicate":rep,"environment_seed":env,
                            "method_decision_seeds":method_seeds})
    experiments["E2"]={"paired_episode_seeds":e2_rows,"methods":list(METHODS)}
    # E3: derive exact scenario seeds from the same P5 SeedSequence hierarchy.
    e3_configs=sorted((ROOT/"configs/phase9/e3_allocator").glob("equal_budget_N*.yaml"))
    e3_rows={}
    for path in e3_configs:
        c=yaml.safe_load(path.read_text())
        n=int(c["agent_counts"][0]); regs=tuple(c["agent_counts"])
        vals=[]
        for i in range(int(c["n_seeds"])):
            vals.append(_seed_value(_scenario_sequence(int(c["seed_base"]),regs,n,i)))
        e3_rows[str(n)]={"seed_base":int(c["seed_base"]),"scenario_seeds":vals,
                         "n_seeds":len(vals),"policy_library":c["policy_library"]}
    wall=load_yaml("configs/phase9/e3_allocator/equal_wallclock.yaml")
    wall_rows=[]
    for n in wall["agent_counts"]:
        for i in range(wall["n_seeds"]):
            wall_rows.append({"N":n,"replicate":i,"scenario_seed":_seed_value(
                _scenario_sequence(int(wall["seed_base"]),tuple(wall["agent_counts"]),int(n),i))})
    experiments["E3"]={"equal_simulation_budget":e3_rows,
        "equal_wallclock":{"seed_base":wall["seed_base"],"scenario_seeds":wall_rows,
                           "wallclock_seconds_per_method_seed":wall["equal_wallclock_seconds"]},
        "trend_bootstrap_seed":3580329708}
    # E4: T1 paired latent-model/environment/policy streams and Arena-N pilot/evaluation.
    t1=[]
    for ep in range(int(e4["t1_episodes"])):
        child=np.random.SeedSequence([int(e4["t1_seed_root"]),ep])
        model_child,env_child,policy_child=child.spawn(3)
        episode_policy_seed=int(np.random.default_rng(policy_child).integers(0,2**31-1))
        t1.append({"episode":ep,"model_spawn_key":list(model_child.spawn_key),
            "environment_spawn_key":list(env_child.spawn_key),"policy_spawn_key":list(policy_child.spawn_key),
            "episode_policy_seed":episode_policy_seed})
    calibration=[int(e4["arena_calibration_seed_root"])+j*100_003
                 for j in range(int(e4["calibration_episodes_per_policy"]))]
    arena=[]
    for ep in range(int(e4["arena_evaluation_episodes"])):
        s=seed(int(e4["arena_evaluation_seed_root"]),ep)
        arena.append({"episode":ep,"scheduler_seed":s+1,"agent_seeds":[seed(s,i) for i in range(len(e4["arena_policies"]))]})
    experiments["E4"]={"T1_episode_streams":t1,"ArenaN_calibration_session_seeds":calibration,
        "ArenaN_evaluation_streams":arena,"B8_seed_base":int(e4["arena_evaluation_seed_root"])+4_000_001,
        "ESS_stress_seed":int(e4["ess_stress_seed"])}
    # E5: freeze all 240 candidate regimes, with 120 held-out regimes by policy.
    regimes=_regime_grid(e5)
    e5_held=[]
    for r in regimes:
        if r["split"]!="heldout_test": continue
        rid=int(r["regime_id"])
        e5_held.append({**r,"pilot_observation_seed":seed(e5["pilot_seed_root"],rid,0,0),
            "pilot_crr_seed":seed(e5["pilot_seed_root"],rid,0,1),
            "evaluation_seeds":[seed(e5["evaluation_seed_root"],rid,rep)
                                 for rep in range(e5["evaluation_replicates_per_regime"])]})
    e5_dev=[]
    for r in regimes:
        if r["split"]!="train_dev": continue
        rid=int(r["regime_id"])
        e5_dev.append({**r,"development_pilot_seed":seed(e5["development_pilot_seed_root"],rid,0,0),
            "development_pilot_crr_seed":seed(e5["development_pilot_seed_root"],rid,0,1),
            "development_evaluation_seeds":[seed(e5["development_seed_root"],rid,rep)
                for rep in range(e5["development_replicates_per_regime"])]})
    experiments["E5"]={"total_regimes":len(regimes),"train_dev_regimes":e5_dev,
        "heldout_test_regimes":e5_held}
    # E6: same environment seed paired across all shift-handling methods.
    experiments["E6"]={scenario:[seed(e6["seed_root"],si,rep)
        for rep in range(e6["n_seeds_per_regime"])] for si,scenario in enumerate(e6["scenarios"])}
    # E7: paired seed across M values for each held-out policy/replicate.
    experiments["E7"]={policy:[{"replicate":rep,"shared_seed_across_M":seed(e7["seed_root"],pi,rep)}
        for rep in range(e7["replicates_per_policy"])]
        for pi,policy in enumerate(e7["heldout_test_policies"])}
    config_paths=sorted(str(p.relative_to(ROOT)) for p in (ROOT/"configs/phase9").rglob("*") if p.is_file())
    source_paths=sorted({p for exp in (e1,e2,e4,e5,e6,e7) for p in exp.get("source_files",[])})
    source_paths += ["scripts/create_phase8_freeze.py","scripts/run_phase9_e3_allocator.py","scripts/run_phase9_all.py",
        "src/triage/experiments/run_phase5_allocator_validation.py",
        "src/triage/experiments/run_phase5_equal_wallclock.py",
        "src/triage/planners/allocator.py","src/triage/planners/triage_policy.py",
        "src/triage/envs/arena_n.py","pyproject.toml","requirements-py313.lock",
        ".python-version","src/triage/__init__.py",
        "src/aether/__init__.py","src/aether/envs/__init__.py",
        "src/aether/envs/t1_repeated_game.py","src/aether/oracles/t1_dp.py",
        "src/aether/estimators/uncertainty.py","src/triage/models/dirichlet_model.py",
        "src/triage/models/changepoint.py","src/triage/envs/__init__.py",
        "src/triage/planners/__init__.py","src/triage/planners/baselines.py",
        "src/triage/planners/bamcp.py","src/triage/planners/arena_probe.py",
        "src/triage/planners/probe.py"]
    config_hashes={p:sha(ROOT/p) for p in config_paths}
    source_hashes={p:sha(ROOT/p) for p in sorted(set(source_paths))}
    retired_roots=[int(x.generate_state(1,dtype=np.uint32)[0])
                   for x in np.random.SeedSequence(2026112901).spawn(20)]
    fresh_roots=[int(e1["seed_root"]),int(e1["reference_seed"]),int(e2["seed_root"]),
        *[int(y["seed_base"]) for y in [yaml.safe_load(p.read_text()) for p in e3_configs]],
        int(wall["seed_base"]),int(e4["t1_seed_root"]),int(e4["arena_calibration_seed_root"]),
        int(e4["arena_evaluation_seed_root"]),int(e4["ess_stress_seed"]),
        int(e4["arena_evaluation_seed_root"])+4_000_001,int(e5["pilot_seed_root"]),
        int(e5["evaluation_seed_root"]),int(e6["seed_root"]),int(e7["seed_root"]),
        3580329708]
    if set(fresh_roots).intersection(retired_roots):
        raise SystemExit("Fresh confirmatory seed roots overlap retired candidate roots")
    manifest={"project":"AETHER","framework":"TRIAGE","phase":"P8",
        "run_id":"AETHER-P8-PREREG-FREEZE-2026-11-29-001",
        "seed_role":"confirmatory_test","generated_at":"2026-11-29",
        "seed_generator":"NumPy SeedSequence; explicit per-experiment hierarchical derivations",
        "master_plan_path":"source/TRIAGE_Master_Plan_v1.md","master_plan_sha256":MASTER_SHA,
        "seed_root_entropy":2026112917,
        "retired_candidate_seed_family":{"entropy":2026112901,
            "derived_roots":retired_roots,
            "reason":"candidate roots were used in reduced dry-run smoke tests before the freeze; permanently excluded from confirmatory use"},
        "fresh_confirmatory_seed_roots":fresh_roots,
        "development_seed_roots":{"E5_pilot":int(e5["development_pilot_seed_root"]),
            "E5_evaluation":int(e5["development_seed_root"])},
        "test_seeds_touched_before_freeze":False,
        "test_seed_lists_frozen_before_any_P9_run":True,
        "config_sha256":config_hashes,"source_sha256":source_hashes,
        "experiments":experiments,
        "note":"Seed identifiers and stream derivations are frozen here. P9 usage is recorded separately in results/phase9/P9_TEST_SEED_USAGE.json; this frozen manifest is never edited after tag creation."}
    manifest_path.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    manifest_sha=sha(manifest_path)
    prereg=f'''# TRIAGE confirmatory pre-registration v1.0 — FROZEN CANDIDATE\n\n**Freeze run ID:** `{manifest['run_id']}`  \n**Date:** 29 November 2026  \n**Master plan SHA-256:** `{MASTER_SHA}`  \n**Seed manifest SHA-256:** `{manifest_sha}`  \n**Seed role:** confirmatory test only.\n\nThis document operationalizes the master plan's E1–E7 labels, which were referenced but not individually defined there. It supplements the frozen master plan and does not edit it. The P9 tests begin only after the Git tag `prereg-freeze` is created.\n\n## Frozen estimands and decision thresholds\n\n- Normalized Arena-N regret is raw regret divided by payoff range **7**. T1 regret is divided by its payoff range **2**.\n- H2 non-inferiority margin: `delta = 0.02` normalized Arena-N regret units.\n- H4 T1 exact-DP proximity margin: `epsilon = 0.02` normalized T1 regret units.\n- H1 EVPI estimator tolerance: RMSE no greater than **0.01 normalized T1 payoff-range units**, evaluated against a 2,000,000-draw numerical reference with its Monte Carlo standard error reported. This is a finite-sample operational tolerance, not an analytic ground truth.\n- H5 success threshold: held-out regime Spearman `rho >= 0.60`, using quality-qualified compute savings as defined below.\n- P5 precision qualification remains distinct: absolute 95% paired CI half-width <=0.01 normalized Arena-N regret; the 0.02 non-inferiority margin is not a precision target.\n\n## E1–E7 mapping and frozen analysis\n\n| Experiment | Hypothesis / question | Frozen design and primary analysis |\n|---|---|---|\n| E1 | H1, RQ1 | T1 one-step fixed-continuation estimator; M={4,8,16,32,64}, rollouts/model={8,32,128}, 30 replicates/cell, CRN on/off paired by seed. Report EVPI bias/RMSE, R_comp vs rollout budget, Qbar error, covariance. H1 tolerance is the threshold above. |\n| E2 | H2, RQ2 | P4 THINK vs B3 high-budget reference (512 sims/decision), B4 Sequential Halving, B5 KG-only, B6 entropy threshold, B7 LUCB stop. Two held-out test-only policies, 30 paired episodes/policy, 6 decisions/episode, THINK/baseline budget 48. Primary H2 test is one-sided 95% paired-bootstrap upper bound for THINK minus high-budget normalized regret <= delta; simulation counts vs B4/B5/B6 reported separately. |\n| E3 | H3, RQ3 | P5 global heap vs equal split, entropy-proportional, round robin and per-agent adaptive, equal total simulation budget; N={4,16,64,256}; 117 paired seeds at N=4/16/64 and 40 at N=256; 30 epochs/run. Report N-by-baseline paired CIs/Wilcoxon/Holm and bootstrap slope of global-minus-equal normalized regret vs log2(N). Separate 0.5s-per-method-seed equal-wall-clock study (30 seeds/N); allocator-call timing only. |\n| E4 | H4, RQ4 | T1: 64 paired episodes, horizon 6, exact Bayes DP, ACT, one-step IDS, B8 and PROBE H_eff scales {0,0.5,1,2,4}; primary PROBE H_eff=1 comparison to ACT and exact DP with epsilon. Arena-N: 30 paired multi-agent episodes, 30 independent calibration sessions/policy, four-agent held-out policy mix, hard deadline retained. B8 exact-DP state-grid calibration and ESS stress reported. |\n| E5 | H5, RQ5 | 240 frozen synthetic regimes: 120 train/dev regimes using two policies and 120 held-out regimes using two unseen policies; vary entropy mixture, context aliasing, shift/no-shift and state stratum. Each held-out regime has 30 independent evaluation replicates; train/dev regimes have 10 descriptive replicates. Pilot CRR is estimated only from separate calibration observations. The train/dev correlation is descriptive and cannot alter the frozen H5 threshold. Primary outcome is Spearman between pilot CRR and *quality-qualified compute-savings fraction*: simulation fraction saved by THINK vs fixed-budget B3, set to zero for a replicate when THINK regret exceeds B3 regret by delta. Bootstrap by regime. |\n| E6 | P7 shift gate / H4 support | Four frozen shift regimes; 40 paired seeds/regime; 150 decisions; compare no forgetting, lambda={0.90,0.97,0.99}, row-wise BOCPD hazard 1/40, and privileged oracle-known-shift reset diagnostic. Recovery: 0.05 normalized-regret band, 10-decision rolling window, 10 consecutive windows; seed-cluster bootstrap CIs for recovery statuses/delay; paired regret CIs and Holm correction. |\n| E7 | Section 8 sensitivity and ablations | Posterior model count M={4,8,16,32,64}, 30 replicates per held-out policy, paired seeds across M. The complete ablation evidence map links CRN/split-sample (E1), no-decomposition (E2), no-PROBE (E4), no-global-allocation (E3), forgetting/H_eff (E4/E6), and context misspecification (E5). No cross-experiment pooling. |\n\n## Splits, seeds, and exclusions\n\n- Test-only policies `test_switchback` and `test_state_aware` were not present in P0–P7 development policy libraries. E5 uses `test_sparse_counter` and `test_guarded_reactive` only for train/dev regime construction; held-out H5 regimes use the two test-only policies above. E3 tests all four newly introduced policies as a separate experiment.\n- Sessions/episodes, not frames or time steps, are the resampling units. Pair methods by the frozen scenario seed. E1 CRN on/off and rollout-budget conditions reuse the same posterior model sample seed.\n- Test seed streams are generated independently per experiment and stored in `prereg/seed_manifest_test.json`. No development seed is reused. The initial candidate family with entropy `2026112901` was retired after reduced smoke tests touched its roots; none of those roots appear in this frozen manifest. The final test family uses entropy `2026112917` and was not used in any dry run.\n- No outcome-based exclusions, trimming, or replacement seeds. A failed run remains a failed run and its seed is not rerun. Only a documented infrastructure failure before the experiment process starts may be classified as not started; it is not replaced by a new seed.\n- Configurations, code, environment lock, and seed manifest are hashed. Every P9 result stores a run ID and source/config hashes.\n\n## Statistical procedures\n\n- H1: mean signed error, RMSE, paired/bootstrap intervals; report numerical-reference Monte Carlo error.\n- H2: paired episode bootstrap, one-sided 95% upper confidence bound for the non-inferiority contrast; no plain t-test substitution.\n- H3: paired seed bootstrap, Wilcoxon signed-rank where appropriate, Holm correction across N-by-baseline comparisons; bootstrap slope across N. Equal-simulation and equal-wall-clock are separate.\n- H4: paired episode bootstrap against exact T1 DP; primary probe-vs-ACT comparison and epsilon bound; Arena-N event-normalized and served-decision-normalized outcomes accompany total reward.\n- H5: Spearman on held-out regimes only, regime bootstrap CI; no test-set model fitting or threshold tuning.\n- E6: paired seed bootstrap and Wilcoxon with Holm correction across the predeclared method-by-regime family; recovery intervals cluster by seed.\n- E7: report all M levels and linked ablations; these are secondary sensitivity analyses and cannot rescue a failed primary hypothesis.\n\n## Freeze integrity\n\nThe master plan remains byte-identical. This preregistration, all P9 configs, seed lists, code, and runtime lock are included in the P8 freeze commit. P9 begins only after the commit and tag `prereg-freeze` exist. The frozen seed manifest is immutable; test-seed use is logged in a separate post-run ledger.\n'''
    prereg_path=ROOT/"prereg/prereg_v1.md"
    prereg_path.write_text(prereg,encoding="utf-8")
    freeze_integrity={"run_id":"AETHER-P8-FREEZE-INTEGRITY-2026-11-29-001",
        "master_plan_sha256":MASTER_SHA,"seed_manifest_sha256":manifest_sha,
        "prereg_sha256":sha(prereg_path),"config_sha256":config_hashes,
        "source_sha256":source_hashes}
    integrity_path=ROOT/"prereg/freeze_integrity.json"
    integrity_path.write_text(json.dumps(freeze_integrity,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"manifest":str(manifest_path.relative_to(ROOT)),"manifest_sha256":manifest_sha,
        "prereg_sha256":freeze_integrity["prereg_sha256"],"freeze_integrity":str(integrity_path.relative_to(ROOT)),
        "prereg":"prereg/prereg_v1.md","experiment_counts":{
        "E1_seed_rows":len(e1_rows),"E2_episodes":len(e2_rows),"E3_Ns":len(e3_rows),
        "E4_T1_episodes":len(t1),"E4_ArenaN_episodes":len(arena),"E5_heldout_regimes":len(e5_held),
        "E6_regimes":len(e6["scenarios"]),"E7_policies":len(e7["heldout_test_policies"]) }},indent=2))

if __name__=="__main__": main()
