"""IDS/V-IDS Monte Carlo convergence diagnostic (development only).

Uses fixed Beta-Bernoulli posterior states, an independent high-sample reference,
and repeated lower-sample estimates. This is a numerical implementation
diagnostic, not a regret-performance benchmark or confirmatory experiment.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
from aether_v6.bandit_baselines import ids_statistics, _best_two_point_mix

CASES = {
    "balanced_2": ([2., 2.], [2., 2.]),
    "imbalanced_3": ([2., 5., 3.], [5., 2., 4.]),
    "close_4": ([18., 17., 16., 15.], [22., 23., 24., 25.]),
    "dominant_3": ([30., 2., 3.], [2., 30., 29.]),
}

def run(reference_samples=300000, sample_sizes=(5000,10000,25000,50000), repeats=5):
    output = {"classification":"development_only_not_confirmatory",
              "reference_samples":reference_samples, "repeats":repeats, "cases":{}}
    for name,(alpha,beta) in CASES.items():
        rd,rg,rv,rp=ids_statistics(alpha,beta,n_samples=reference_samples,seed=99173)
        ref_i=_best_two_point_mix(rd,rg); ref_v=_best_two_point_mix(rd,rv)
        best_i=float((ref_i@rd)**2/max(ref_i@rg,1e-12))
        best_v=float((ref_v@rd)**2/max(ref_v@rv,1e-12))
        case={"reference_ids_ratio":best_i,"reference_vids_ratio":best_v,"levels":{}}
        for n in sample_sizes:
            feature=[]; ratio_i=[]; ratio_v=[]
            for rep in range(repeats):
                d,g,v,pstar=ids_statistics(alpha,beta,n_samples=n,seed=12000+rep)
                feature.append([np.sqrt(np.mean((d-rd)**2)),
                                np.sqrt(np.mean((g-rg)**2)),
                                np.sqrt(np.mean((v-rv)**2)),
                                np.sqrt(np.mean((pstar-rp)**2))])
                pi=_best_two_point_mix(d,g); pv=_best_two_point_mix(d,v)
                ratio_i.append(float((pi@rd)**2/max(pi@rg,1e-12)))
                ratio_v.append(float((pv@rd)**2/max(pv@rv,1e-12)))
            f=np.asarray(feature)
            case["levels"][str(n)]={
                "delta_rmse_mean":float(f[:,0].mean()),
                "mutual_information_rmse_mean":float(f[:,1].mean()),
                "variance_information_rmse_mean":float(f[:,2].mean()),
                "optimal_arm_probability_rmse_mean":float(f[:,3].mean()),
                "ids_reference_objective_relative_excess_mean":float(np.mean(np.asarray(ratio_i)/best_i-1)) if best_i>1e-12 else None,
                "vids_reference_objective_relative_excess_mean":float(np.mean(np.asarray(ratio_v)/best_v-1)) if best_v>1e-12 else None,
            }
        output["cases"][name]=case
    return output

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--reference-samples",type=int,default=500000)
    parser.add_argument("--repeats",type=int,default=5)
    parser.add_argument("--output",default="results/dev/ids_vids_mc_convergence_v6_6.json")
    args=parser.parse_args()
    result=run(reference_samples=args.reference_samples,repeats=args.repeats)
    path=Path(args.output); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2)+"\\n")
    print(path)
