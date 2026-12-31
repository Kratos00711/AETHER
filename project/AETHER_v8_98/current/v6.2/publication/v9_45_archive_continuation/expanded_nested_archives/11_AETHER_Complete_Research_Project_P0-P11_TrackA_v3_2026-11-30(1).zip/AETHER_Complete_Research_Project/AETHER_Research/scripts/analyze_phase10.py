"""Cross-phase analysis of frozen P9 confirmatory outputs. Does not mutate P9 data."""
from __future__ import annotations
import csv, hashlib, json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
P9=ROOT/"results/phase9"
OUT=ROOT/"results/phase10"
FIG=ROOT/"docs/phase10/figures"

def load(name): return json.loads((P9/name).read_text(encoding="utf-8"))
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def write_csv(path, rows, fields):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
def f(x,n=4): return f"{x:.{n}f}"

def main():
    index=json.loads((P9/"P9_RUN_INDEX.json").read_text())
    if not index.get("all_experiments_completed"):
        raise SystemExit("P10 requires completed P9 index")
    results={k:load(Path(v["path"]).name) for k,v in index["results"].items()}
    for k,v in index["results"].items():
        path=ROOT/v["path"]
        if sha(path)!=v["sha256"]: raise SystemExit(f"P9 result hash mismatch: {k}")
    e1,e2,e3,e4,e5,e6,e7=(results[x] for x in ("E1","E2","E3","E4","E5","E6","E7"))

    # H1
    h1_all=all(bool(v) for v in e1["h1_evpi_tolerance_met_at_each_M"].values())
    h1_rows=[]
    for m,rollouts in e1["summaries"].items():
        for r,arms in rollouts.items():
            for arm,stats in arms.items():
                h1_rows.append({"M":int(m),"rollouts_per_model":int(r),"arm":arm,
                    "evpi_rmse_normalized":stats["evpi_rmse_normalized"],
                    "mean_evpi_error_normalized":stats["mean_evpi_error_normalized"],
                    "mean_rcomp_normalized":stats["mean_rcomp_normalized"],
                    "rcomp_ci95_lower":stats["rcomp_ci95"][0],"rcomp_ci95_upper":stats["rcomp_ci95"][1]})
    write_csv(OUT/"E1_ESTIMATOR_PARETO.csv",h1_rows,list(h1_rows[0]))

    # H2 Pareto
    e2_rows=[]
    for method,stats in e2["summaries"].items():
        e2_rows.append({"method":method,"mean_simulations_per_decision":stats["mean_simulations_per_decision"],
            "mean_normalized_decision_regret":stats["mean_normalized_decision_regret"],
            "mean_cumulative_reward":stats["mean_cumulative_reward"]})
    write_csv(OUT/"E2_THINK_PARETO.csv",e2_rows,list(e2_rows[0]))

    # H3 equal simulation and equal wall-clock
    e3_rows=[]; e3_wall_rows=[]; h3_diffs={}
    for n,d in e3["equal_simulation_budget"]["per_N"].items():
        s=d["summaries_by_N"][n]
        c=d["paired_comparisons_by_N"][n]
        h3_diffs[n]=c["equal_split"]
        for method,stats in s.items():
            e3_rows.append({"N":int(n),"method":method,"mean_normalized_decision_regret":stats["mean_decision_regret"],
                "mean_jain_simulation_fairness":stats["mean_jain_simulation_fairness"],
                "mean_simulations_per_run":stats["mean_simulations_per_run"],
                "mean_allocation_call_latency_mean_seconds":stats["mean_allocation_call_latency_mean_seconds"],
                "mean_allocation_call_latency_p95_seconds":stats["mean_allocation_call_latency_p95_seconds"]})
    for n,methods in e3["equal_wallclock"]["summaries_by_N"].items():
        for method,stats in methods.items():
            e3_wall_rows.append({"N":int(n),"method":method,
                "mean_normalized_decision_regret":stats["mean_decision_regret"],
                "mean_decisions_per_second":stats["mean_decisions_per_second"],
                "mean_simulations_per_second":stats["mean_simulations_per_second"],
                "mean_reward_per_second":stats["mean_reward_per_second"],
                "mean_call_latency_p95_seconds":stats["mean_call_latency_p95_seconds"]})
    write_csv(OUT/"E3_EQUAL_SIMULATION_PARETO.csv",e3_rows,list(e3_rows[0]))
    write_csv(OUT/"E3_EQUAL_WALLCLOCK_PARETO.csv",e3_wall_rows,list(e3_wall_rows[0]))

    # H4
    t1=e4["t1_probe_validation"]; arena=e4["arena_n_probe_validation"]
    h4=t1["canonical_probe_vs_act"]
    # H5 regime phase diagram
    h5_rows=[r for r in e5["regimes"] if r["split"]=="heldout_test"]
    h5_csv=[{k:r[k] for k in ["regime_id","policy","evaluation_policy","entropy_mix","context_aliasing","shifted",
        "state_stratum","pilot_crr","pilot_evpi","pilot_rcomp","mean_compute_savings_fraction",
        "mean_quality_qualified_savings_fraction","mean_think_minus_fixed_regret_normalized",
        "fraction_noninferior_at_delta","mean_think_simulations","mean_fixed_simulations"]} for r in h5_rows]
    write_csv(OUT/"H5_HELDOUT_PHASE_DIAGRAM.csv",h5_csv,list(h5_csv[0]))

    # E6 summary and recovery inference
    e6_rows=[]; recovery_rows=[]; forgetting_comparisons=[]
    for scenario,methods in e6["aggregates"].items():
        for method,stats in methods.items():
            e6_rows.append({"scenario":scenario,"method":method,"n_seeds":stats["n_seeds"],
                "mean_cumulative_normalized_regret":stats["mean_cumulative_normalized_regret"],
                "cumulative_regret_ci95_lower":stats["cumulative_regret_mean_ci95"][0],
                "cumulative_regret_ci95_upper":stats["cumulative_regret_mean_ci95"][1],
                "recovery_observed_fraction":stats["recovery_observed_fraction"],
                "not_recovered_fraction":stats["not_recovered_fraction"],
                "median_recovery_delay_ticks":stats["median_recovery_delay_ticks"],
                "bocpd_detection_success_fraction":stats["bocpd_detection_success_fraction"]})
            inf=e6["recovery_inference"][scenario][method]
            recovery_rows.append({"scenario":scenario,"method":method,
                **{f"point_{k}":v for k,v in inf["point_estimates"].items()},
                **{f"ci_{k}_lower":v[0] for k,v in inf["seed_cluster_bootstrap_95_ci"].items() if isinstance(v,list)},
                **{f"ci_{k}_upper":v[1] for k,v in inf["seed_cluster_bootstrap_95_ci"].items() if isinstance(v,list)}})
    for item in e6["paired_method_comparisons"]:
        if item["method"]=="forgetting_0.90": forgetting_comparisons.append(item)
    write_csv(OUT/"E6_SHIFT_REGIME_SUMMARY.csv",e6_rows,list(e6_rows[0]))
    write_csv(OUT/"E6_RECOVERY_SEED_CLUSTER_CI.csv",recovery_rows,sorted({k for r in recovery_rows for k in r}))

    # E7 sensitivity
    e7_rows=[]
    for m,s in e7["posterior_model_sensitivity"].items():
        e7_rows.append({"M":int(m),"n":s["n"],"mean_normalized_regret":s["mean_normalized_regret"],
            "mean_simulations":s["mean_simulations"],"mean_crr":s["mean_crr"],"mean_evpi":s["mean_evpi"]})
    write_csv(OUT/"E7_POSTERIOR_MODEL_SENSITIVITY.csv",e7_rows,list(e7_rows[0]))

    # Gate ledger
    h2=e2["noninferiority_vs_high_budget_reference"]
    h3=e3["equal_simulation_budget"]["h3_gap_growth"]
    h5=e5["heldout_primary"]
    claim_ledger={
      "H1":{"status":"FAIL","criterion":"EVPI RMSE <=0.01 normalized at every M",
        "observed":e1["h1_evpi_tolerance_met_at_each_M"],"reference_is_analytic":e1["evpi_reference"]["reference_is_analytic"],
        "reference_samples":e1["evpi_reference"]["samples"],"reference_mc_se_raw":e1["evpi_reference"]["mc_standard_error"]},
      "H2":{"status":"FAIL","criterion":"one-sided 95% upper bound on P4-minus-high-budget regret <=0.02",
        "noninferiority":h2,"simulation_savings_vs_baselines":e2["simulation_savings_vs_baselines"]},
      "H3":{"status":"FAIL","criterion":"global allocator beats equal split and advantage gap grows with N",
        "h3_gap_growth":h3,"global_minus_equal_by_N":h3_diffs,
        "interpretation":"N16/N64/N256 paired intervals favour equal split; N4 is inconclusive; slope interval includes zero."},
      "H4":{"status":"FAIL","criterion":"PROBE improves on ACT and stays within epsilon=0.02 normalized regret of exact T1 DP",
        "t1_probe_vs_act":h4,"t1_probe_vs_ids_mean_difference":h4["probe_minus_ids_regret_normalized"],
        "within_epsilon_of_exact":h4["within_epsilon_of_exact"],
        "arena_n_reward_per_event_ci95":arena["paired_reward_per_event_ci95"],
        "arena_n_reward_per_served_decision_ci95":arena["paired_reward_per_served_decision_ci95"],
        "b8_exact_dp_calibration":e4["b8_exact_dp_calibration"]["summary_by_budget"]},
      "H5":{"status":"FAIL","criterion":"held-out Spearman pilot CRR vs quality-qualified savings >=0.60",
        "heldout_primary":h5,"development_descriptive_only":e5["development_descriptive_only"],
        "secondary":e5["secondary"]},
      "P7_shift_handling":{"status":"MIXED","forgetting_0.90_paired_tests":forgetting_comparisons,
        "bocpd_detection_fraction_by_regime":{sc:{m:stats["bocpd_detection_success_fraction"] for m,stats in methods.items()}
            for sc,methods in e6["aggregates"].items()},
        "recovery_uncertainty":"seed-cluster bootstrap 95% CIs reported in E6_RECOVERY_SEED_CLUSTER_CI.csv"},
      "E7_sensitivity":{"status":"NO_MONOTONIC_M_BENEFIT","posterior_model_sensitivity":e7["posterior_model_sensitivity"]}
    }
    (OUT/"P10_CLAIM_LEDGER.json").write_text(json.dumps(claim_ledger,indent=2)+"\n")

    # Charts
    FIG.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots()
    for row in e2_rows:
        ax.scatter(row["mean_simulations_per_decision"],row["mean_normalized_decision_regret"],label=row["method"])
        ax.annotate(row["method"],(row["mean_simulations_per_decision"],row["mean_normalized_decision_regret"]),fontsize=7)
    ax.set_xlabel("Mean simulations per decision"); ax.set_ylabel("Mean normalized decision regret")
    ax.set_title("E2: THINK compute–regret comparison"); fig.tight_layout(); fig.savefig(FIG/"E2_THINK_PARETO.png",dpi=180); plt.close(fig)

    fig,ax=plt.subplots()
    methods=sorted({r["method"] for r in e3_rows})
    ns=sorted({r["N"] for r in e3_rows})
    for method in methods:
        rows=sorted([r for r in e3_rows if r["method"]==method],key=lambda r:r["N"])
        ax.plot([r["N"] for r in rows],[r["mean_normalized_decision_regret"] for r in rows],marker="o",label=method)
    ax.set_xscale("log",base=2); ax.set_xlabel("Number of agents N"); ax.set_ylabel("Mean normalized decision regret")
    ax.set_title("E3: equal simulation budget across agent counts"); ax.legend(fontsize=7); fig.tight_layout()
    fig.savefig(FIG/"E3_EQUAL_SIMULATION_PARETO.png",dpi=180); plt.close(fig)

    fig,ax=plt.subplots()
    ax.scatter([r["pilot_crr"] for r in h5_rows],[r["mean_quality_qualified_savings_fraction"] for r in h5_rows],alpha=.7)
    ax.set_xlabel("Pilot CRR"); ax.set_ylabel("Quality-qualified compute savings fraction")
    ax.set_title(f"E5 held-out regimes: Spearman rho={h5['spearman_pilot_crr_vs_quality_qualified_savings']:.3f}")
    fig.tight_layout(); fig.savefig(FIG/"E5_CRR_PREDICTIVE_INDEX.png",dpi=180); plt.close(fig)

    fig,ax=plt.subplots()
    shift_methods=["no_forgetting","forgetting_0.90","bocpd_hazard_1_over_40","oracle_known_shift_reset"]
    scenarios=list(e6["aggregates"].keys())
    for method in shift_methods:
        vals=[e6["aggregates"][sc][method]["mean_cumulative_normalized_regret"] for sc in scenarios]
        ax.plot(range(len(scenarios)),vals,marker="o",label=method)
    ax.set_xticks(range(len(scenarios)),[s.replace("_","\n") for s in scenarios])
    ax.set_ylabel("Mean cumulative normalized regret"); ax.set_title("E6: shift-regime cumulative regret")
    ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(FIG/"E6_SHIFT_REGIME_REGRET.png",dpi=180); plt.close(fig)

    fig,ax=plt.subplots()
    ms=[int(x) for x in e7["posterior_model_sensitivity"]]
    vals=[e7["posterior_model_sensitivity"][str(m)]["mean_normalized_regret"] for m in ms]
    ax.plot(ms,vals,marker="o"); ax.set_xlabel("Posterior models M"); ax.set_ylabel("Mean normalized regret")
    ax.set_title("E7: posterior sample-count sensitivity"); fig.tight_layout()
    fig.savefig(FIG/"E7_POSTERIOR_MODEL_SENSITIVITY.png",dpi=180); plt.close(fig)

    # Report
    e1_m64=e1["summaries"]["64"]["8"]["crn"]
    e2ni=h2
    e3n64=e3["equal_simulation_budget"]["per_N"]["64"]["paired_comparisons_by_N"]["64"]["equal_split"]
    report=f'''# P10 — Cross-phase analysis and claim ledger

**Run ID:** AETHER-P10-ANALYSIS-2026-11-29-001  
**Inputs:** completed P9 E1–E7 results, P9 run index and usage ledger.  
**Master plan:** unchanged; SHA-256 `{index['master_plan_sha256']}`.  
**Scope:** secondary analysis only. P9 raw results are not modified.

## Executive result

The registered confirmatory evidence does **not** support the central superiority/predictive claims H1–H5. H1, H2, H3, H4 and H5 fail their pre-registered decision rules. The strongest positive confirmatory finding is the lower cumulative regret of λ=0.90 forgetting versus no forgetting across the four synthetic shift regimes; the BOCPD alarm detector still records zero detections at its registered threshold. These results support a narrower paper framing around decomposition diagnostics, explicit failure boundaries, and shift adaptation—not a broad claim that TRIAGE outperforms established baselines.

## Hypothesis decision table

| Hypothesis | Result | Evidence |
|---|---|---|
| H1 — estimator accuracy | **FAIL** | EVPI RMSE tolerance fails at every M. At M=64, RMSE={e1_m64['evpi_rmse_normalized']:.5f}; tolerance=0.01. Numerical reference uses 2,000,000 draws (SE {e1['evpi_reference']['mc_standard_error']:.6f} raw), not an analytic EVPI oracle. |
| H2 — THINK non-inferiority | **FAIL** | P4-minus-reference mean {h2['mean_p4_minus_high_reference_normalized_regret']:.5f}; one-sided 95% upper bound {h2['one_sided_95_upper_bound']:.5f} exceeds δ=0.02. THINK uses {e2['summaries']['P4_THINK']['mean_simulations_per_decision']:.2f} simulations/decision vs 48 for the adaptive baselines. |
| H3 — shared allocator | **FAIL** | At N=64, global-minus-equal regret {e3n64['mean_difference_global_minus_baseline']:.5f}, 95% CI [{e3n64['paired_bootstrap_95_ci'][0]:.5f},{e3n64['paired_bootstrap_95_ci'][1]:.5f}], favouring equal split. Growth slope CI [{h3['bootstrap_95_ci'][0]:.6f},{h3['bootstrap_95_ci'][1]:.6f}] includes zero. |
| H4 — PROBE | **FAIL** | PROBE does not significantly improve T1 regret over ACT/IDS and does not meet ε=0.02 vs exact DP. Arena-N normalized reward intervals include zero. |
| H5 — CRR predictive index | **FAIL** | Held-out Spearman ρ={h5['spearman_pilot_crr_vs_quality_qualified_savings']:.3f}, 95% CI [{h5['bootstrap_95_ci_by_regime'][0]:.3f},{h5['bootstrap_95_ci_by_regime'][1]:.3f}], below threshold 0.60. Development-only ρ={e5['development_descriptive_only']['spearman_pilot_crr_vs_quality_qualified_savings']:.3f}; sign does not generalize. |

## E3 allocation: equal budget versus equal wall-clock

At equal simulation budget, the global heap allocator has higher normalized regret than equal split at N=16,64,256; N=4 is inconclusive. Jain simulation fairness is also lower for global allocation (approximately 0.74–0.85) than equal split (approximately 0.98). The estimated global-minus-equal slope over log2(N) is {h3['slope_per_log2_N']:.6f} with 95% CI [{h3['bootstrap_95_ci'][0]:.6f},{h3['bootstrap_95_ci'][1]:.6f}], so the claimed advantage-growth pattern is not supported.

Under equal allocator-call wall-clock, global allocation has much lower decisions/s and simulations/s and higher p95 call latency. Its lower “regret per second” must not be interpreted as better decision quality in isolation: the allocator completes far fewer decisions in the same time window. The paired mean per-decision regret and reward/s are the more interpretable quality/throughput quantities. See `E3_EQUAL_WALLCLOCK_PARETO.csv`.

The E3 sample counts match the historical P5 precision-qualified design (30,30,117,40). However, the new held-out policy mix yields wider intervals at N=4 and N=16 than the historical P5 development data. Do not transfer the historical precision claim to these new P9 intervals.

### B8 exact-DP calibration

The B8-style planner was checked against exact T1 DP on 25 reachable belief states with three replicates per state. Mean exact root-action regret was 0.0390 (95% state-cluster CI [0.0181,0.0623]) at 256 simulations, 0.0387 [0.0205,0.0596] at 512, and 0.0159 [0.0046,0.0300] at 2048. This is a useful calibration check, but it is not an independent second BAMCP implementation or external validation.

## E5 predictive-index phase diagram

The 120 held-out regimes show a negative pilot-CRR association with quality-qualified savings. Average quality-qualified savings are {e5['secondary']['mean_quality_qualified_savings_fraction']:.3f}, and {e5['secondary']['fraction_regimes_noninferior']:.1%} of regimes meet the per-regime non-inferiority summary rule, but CRR does not rank those savings. This means the savings mechanism may exist while CRR is a poor predictor of where it occurs.

## E6 shift handling

λ=0.90 has lower cumulative normalized regret than no forgetting in all four registered regimes; the paired Wilcoxon tests remain significant after Holm correction. Recovery status and delay now have seed-cluster bootstrap intervals. BOCPD detection success remains 0 in all four regimes at threshold 0.25; this is a negative detection result, not a tuning invitation. The oracle-known-shift reset is a privileged diagnostic, not a theoretical upper bound.

## E7 posterior sample sensitivity

The M-grid {4,8,16,32,64} shows no monotonic reduction in normalized regret as posterior sample count increases. The low-M implementation is operationally cheaper, but this study does not establish a universal optimal M or an accuracy/compute frontier beyond this synthetic setup.

## Evidence boundaries and publication implications

1. The testbed is synthetic Arena-N/T1; no external-game or real-opponent generalization claim is supported.
2. The EVPI reference is numerical, not analytic; the full noisy multi-step split-sample estimator claim remains open.
3. The one-step IDS baseline is not a multi-step optimal IDS implementation; B8 is an approximate BAMCP-style baseline with exact-DP calibration, not an independently reviewed second BAMCP implementation.
4. The equal-wall-clock allocator timing is allocator-call only; it excludes environment stepping and logging.
5. The E3 original and amendment-1 seed families were retired without result outputs. E3 amendment 2 is the only E3 confirmatory result used in this analysis; all seed-use history is retained in the usage ledger.
6. No firstness, novelty, or state-of-the-art claim is made. P11 novelty search and independent red-team review are still required.

## Files

- `results/phase10/P10_CLAIM_LEDGER.json`
- `results/phase10/E1_ESTIMATOR_PARETO.csv`
- `results/phase10/E2_THINK_PARETO.csv`
- `results/phase10/E3_EQUAL_SIMULATION_PARETO.csv`
- `results/phase10/E3_EQUAL_WALLCLOCK_PARETO.csv`
- `results/phase10/H5_HELDOUT_PHASE_DIAGRAM.csv`
- `results/phase10/E6_SHIFT_REGIME_SUMMARY.csv`
- `results/phase10/E6_RECOVERY_SEED_CLUSTER_CI.csv`
- `results/phase10/E7_POSTERIOR_MODEL_SENSITIVITY.csv`
- `docs/phase10/figures/`
'''
    (ROOT/"docs/phase10/P10_CROSS_PHASE_ANALYSIS_REPORT.md").write_text(report,encoding="utf-8")
    p10={"run_id":"AETHER-P10-ANALYSIS-2026-11-29-001","analysis_date":"2026-11-29",
        "analysis_script_sha256":sha(ROOT/"scripts/analyze_phase10.py"),
        "p9_run_index_sha256":sha(P9/"P9_RUN_INDEX.json"),
        "p9_usage_ledger_sha256":sha(P9/"P9_TEST_SEED_USAGE.json"),
        "master_plan_sha256":index["master_plan_sha256"],"claim_ledger":claim_ledger,
        "claim_ledger_sha256":sha(OUT/"P10_CLAIM_LEDGER.json"),
        "report_sha256":sha(ROOT/"docs/phase10/P10_CROSS_PHASE_ANALYSIS_REPORT.md"),
        "input_result_sha256":{k:v["sha256"] for k,v in index["results"].items()},
        "generated_files":["docs/phase10/P10_CROSS_PHASE_ANALYSIS_REPORT.md"]+
            [str(p.relative_to(ROOT)) for p in sorted(list(OUT.glob('*'))+list(FIG.glob('*'))) if p.is_file() and p.name!="P10_ANALYSIS_RESULTS.json"]+
            ["results/phase10/P10_ANALYSIS_RESULTS.json"]}
    (OUT/"P10_ANALYSIS_RESULTS.json").write_text(json.dumps(p10,indent=2)+"\n")
    print(json.dumps({"run_id":p10["run_id"],"claims":{k:v["status"] for k,v in claim_ledger.items()},
        "report":"docs/phase10/P10_CROSS_PHASE_ANALYSIS_REPORT.md"},indent=2))

if __name__=="__main__": main()
