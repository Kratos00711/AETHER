"""Hierarchical uncertainty audit of v6.35 nested UCT data (v6.36).

Reuses the immutable v6.35 development records. Resamples worlds first and
search replicates within selected worlds; no tuning or confirmatory claim.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np

B=2000
SEED=636035
GRID=(0.5,float(np.sqrt(2.0)),2.0)
CONDITIONS=((3,'correlated_gaussian'),(3,'uncorrelated_uniform'),(4,'correlated_gaussian'),(4,'uncorrelated_uniform'))

def percentile_ci(x):
    return [float(v) for v in np.quantile(np.asarray(x),[.025,.975])]

def hierarchical_draw(matrix,rng):
    # matrix shape worlds x replicates; resample clusters then rows within clusters
    nw,nr=matrix.shape
    world_idx=rng.integers(0,nw,size=nw)
    vals=np.empty((nw,nr))
    for j,w in enumerate(world_idx):
        vals[j]=matrix[w,rng.integers(0,nr,size=nr)]
    return vals

def main():
    root=Path(__file__).resolve().parents[1]
    source=root/'results/dev/uct_variance_decomposition_v6_35.json'
    data=json.loads(source.read_text())
    rec=data['world_replicate_records']
    rng=np.random.default_rng(SEED)
    output=[]
    for depth,model in CONDITIONS:
      mats={}
      for c in GRID:
        mat=np.empty((24,4))
        for w in range(24):
          for r in range(4):
            matches=[x['mean_four_candidate_regret'] for x in rec if x['depth']==depth and x['reward_model']==model and x['exploration']==c and x['world_index']==w and x['replicate']==r]
            if len(matches)!=1: raise ValueError(f'Expected one record, got {len(matches)}')
            mat[w,r]=matches[0]
        mats[c]=mat
      cell=[]
      for c,mat in mats.items():
        boot=np.empty(B)
        for b in range(B): boot[b]=hierarchical_draw(mat,rng).mean()
        world_means=mat.mean(axis=1)
        within_sd=mat.std(axis=1,ddof=1)
        corr=float(np.corrcoef(world_means,within_sd)[0,1]) if np.std(within_sd)>0 else None
        corr_boot=[]
        for b in range(B):
          sample=hierarchical_draw(mat,rng)
          wm=sample.mean(axis=1); ws=sample.std(axis=1,ddof=1)
          if np.std(wm)>0 and np.std(ws)>0: corr_boot.append(float(np.corrcoef(wm,ws)[0,1]))
        cell.append({'exploration':c,'mean_regret':float(mat.mean()),'hierarchical_bootstrap_95pct_ci':percentile_ci(boot),
          'worlds':24,'replicates_per_world':4,'within_world_sd_mean':float(within_sd.mean()),
          'world_mean_vs_within_sd_correlation':corr,'correlation_bootstrap_95pct_ci':percentile_ci(corr_boot) if corr_boot else None})
      contrasts=[]
      for a,b in ((0.5,float(np.sqrt(2.0))),(0.5,2.0),(float(np.sqrt(2.0)),2.0)):
        diff=mats[a]-mats[b]
        boot=np.empty(B)
        for i in range(B): boot[i]=hierarchical_draw(diff,rng).mean()
        contrasts.append({'contrast':f'{a:g} minus {b:g}','mean_paired_difference':float(diff.mean()),
          'hierarchical_bootstrap_95pct_ci':percentile_ci(boot),
          'interpretation':'positive means first coefficient has higher regret'})
      output.append({'depth':depth,'reward_model':model,'coefficient_summaries':cell,'paired_world_contrasts':contrasts})
    result={'experiment':'uct_hierarchical_bootstrap_audit_v6_36','classification':'development uncertainty analysis of v6.35 data; not confirmatory; no retuning',
      'source':'results/dev/uct_variance_decomposition_v6_35.json','bootstrap':{'replicates':B,'seed':SEED,'resampling':'sample 24 worlds with replacement; within each sampled world sample 4 search replicates with replacement; aggregate equal-weight world-replicate observations'},
      'limitations':['Only 24 worlds and 4 search replicates per world are available; bootstrap intervals do not create new independent evidence.','Percentile intervals may be unstable with few clusters.','Four candidate state-actions were averaged before resampling; no pseudoreplication across candidates.','The association between world mean regret and within-world replicate SD is descriptive and not causal.','v6.35 data are development data; this analysis is not preregistered or confirmatory.'],
      'conditions':output}
    dest=root/'results/dev/uct_hierarchical_bootstrap_v6_36.json'
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'output':str(dest),'conditions':output},indent=2))
if __name__=='__main__': main()
