"""G2 plug-in regret-estimator calibration on exact finite latent-world models.

Development diagnostic only. It uses known finite world distributions, independent
randomized policy actions, and paired Monte Carlo worlds. It does not establish
calibration for the full sequential Arena or authorize confirmatory experiments.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np


def run_case(probabilities, q_values, policy_probabilities, sample_sizes, replicates, seed):
    p=np.asarray(probabilities,dtype=float)
    qv=np.asarray(q_values,dtype=float)
    policy=np.asarray(policy_probabilities,dtype=float)
    p=p/p.sum(); policy=policy/policy.sum()
    mu=p@qv
    best=int(np.argmax(mu))
    true_evpi=float(p@qv.max(axis=1)-mu.max())
    true_policy=float(mu@policy)
    true_rcomp=float(mu.max()-true_policy)
    true_total=true_evpi+true_rcomp
    rng=np.random.default_rng(seed)
    output=[]
    for n in sample_sizes:
        ix=rng.choice(len(p),size=(replicates,n),p=p)
        q=qv[ix]
        actions=rng.choice(qv.shape[1],size=(replicates,n),p=policy)
        rows=np.arange(replicates)[:,None]
        cols=np.arange(n)[None,:]
        perfect=q.max(axis=2).mean(axis=1)
        means=q.mean(axis=1)
        bayes=means.max(axis=1)
        policy_value=q[rows,cols,actions].mean(axis=1)
        estimates=np.stack([perfect-bayes,bayes-policy_value,perfect-policy_value],axis=1)
        # Pointwise influence-function SE is regular only with a unique best action.
        z_ev=q.max(axis=2)-q[:,:,best]
        z_rc=q[:,:,best]-q[rows,cols,actions]
        z_total=q.max(axis=2)-q[rows,cols,actions]
        se=np.stack([z_ev.std(axis=1,ddof=1),z_rc.std(axis=1,ddof=1),
                     z_total.std(axis=1,ddof=1)],axis=1)/np.sqrt(n)
        truth=np.array([true_evpi,true_rcomp,true_total])
        coverage=np.mean(np.abs(estimates-truth)<=1.96*se,axis=0)
        names=("EVPI","R_comp","R_total")
        summary={"n_worlds":int(n),"replicates":int(replicates)}
        for j,name in enumerate(names):
            summary[name]={
                "truth":float(truth[j]),
                "mean_estimate":float(estimates[:,j].mean()),
                "bias":float(estimates[:,j].mean()-truth[j]),
                "empirical_sd":float(estimates[:,j].std(ddof=1)),
                "normal_95ci_coverage":float(coverage[j]),
                "mean_95ci_width":float((3.92*se[:,j]).mean()),
            }
        output.append(summary)
    return {
        "classification":"development_only_not_confirmatory",
        "seed":int(seed),"replicates_per_sample_size":int(replicates),
        "population_means":mu.tolist(),"population_best_action":best,
        "policy_probabilities":policy.tolist(),
        "cases":output,
    }


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--replicates",type=int,default=2000)
    ap.add_argument("--seed",type=int,default=20261201)
    ap.add_argument("--output",default="results/dev/g2_plugin_estimator_calibration_v6_3.json")
    args=ap.parse_args()
    unique_q=np.array([[.95,.30,.45],[.85,.55,.20],[.20,.90,.40],
                       [.40,.82,.55],[.35,.50,.88],[.55,.42,.78]])
    unique_p=np.array([.12,.18,.20,.16,.19,.15])
    unique_policy=np.array([.45,.35,.20])
    unique=run_case(unique_p,unique_q,unique_policy,[32,64,128,256,512,1024,2048],
                    args.replicates,args.seed)
    tie_q=np.array([[1.,0.],[0.,1.],[.5,.5],[.2,.2]])
    tie_p=np.repeat(.25,4)
    tie_policy=np.array([.5,.5])
    tie=run_case(tie_p,tie_q,tie_policy,[32,64,128,256,512,1024],
                 args.replicates,args.seed+1)
    result={"unique_best_action":unique,"tied_best_actions":tie}
    path=Path(args.output); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2)+"\\n")
    print(path)


if __name__=="__main__":
    main()
