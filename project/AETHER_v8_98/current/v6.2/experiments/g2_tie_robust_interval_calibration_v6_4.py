"""Development-only coverage/width study for tie-robust Hoeffding intervals."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
from aether_v6.g2_intervals import regret_component_intervals

CASES = {
    'unique_best': (np.array([.12,.18,.20,.16,.19,.15]), np.array([
        [.95,.30,.45],[.85,.55,.20],[.20,.90,.40],[.40,.82,.55],
        [.35,.50,.88],[.55,.42,.78]]), np.array([.45,.35,.20])),
    'tied_best': (np.ones(4)/4, np.array([[1.,0.],[0.,1.],[.5,.5],[.2,.2]]), np.array([.5,.5])),
}


def run(replicates=1000, sample_sizes=(32,64,128,256), alpha=.05, seed=700000):
    out={'classification':'development_only_not_confirmatory','method':'bonferroni_simultaneous_hoeffding_known_bounds',
         'replicates':replicates,'alpha':alpha,'sample_sizes':list(sample_sizes),'cases':{}}
    for ci,(name,(p,worlds,pi)) in enumerate(CASES.items()):
        mu=p@worlds
        truth={'evpi':float(p@worlds.max(axis=1)-mu.max()),
               'rcomp':float(mu.max()-p@worlds@pi),
               'rtotal':float(p@(worlds.max(axis=1)-worlds@pi))}
        rows=[]
        for n in sample_sizes:
            rng=np.random.default_rng(seed+ci*10000+n)
            hits={k:0 for k in truth}; widths={k:[] for k in truth}
            for _ in range(replicates):
                idx=rng.choice(len(p),size=n,p=p); q=worlds[idx]
                actions=rng.choice(len(pi),size=n,p=pi)
                intervals=regret_component_intervals(q,actions,alpha=alpha)
                for k,t in truth.items():
                    lo,hi=intervals[k]
                    hits[k]+=int(lo<=t<=hi); widths[k].append(hi-lo)
            rows.append({'n':n,'coverage':{k:hits[k]/replicates for k in truth},
                         'mean_width':{k:float(np.mean(widths[k])) for k in truth}})
        out['cases'][name]={'truth':truth,'rows':rows}
    return out

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--replicates',type=int,default=1000)
    ap.add_argument('--output',default='results/dev/g2_tie_robust_interval_calibration_v6_4.json')
    args=ap.parse_args(); result=run(args.replicates)
    path=Path(args.output); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2)+'\n'); print(path)
