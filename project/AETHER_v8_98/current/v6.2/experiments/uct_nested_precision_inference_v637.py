"""World-cluster bootstrap summaries for the v6.37 nested development run."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
B=5000
SEED=637037
GRID=(0.5,float(np.sqrt(2.0)),2.0)
CONDITIONS=((3,'correlated_gaussian'),(3,'uncorrelated_uniform'),(4,'correlated_gaussian'),(4,'uncorrelated_uniform'))
def ci(x): return [float(z) for z in np.quantile(np.asarray(x),[.025,.975])]
def main():
 root=Path(__file__).resolve().parents[1]; d=json.loads((root/'results/dev/uct_nested_precision_audit_v6_37.json').read_text()); rec=d['world_replicate_records']; rng=np.random.default_rng(SEED); output=[]
 for depth,model in CONDITIONS:
  mats={c:np.array([[next(x['mean_four_candidate_regret'] for x in rec if x['depth']==depth and x['reward_model']==model and x['exploration']==c and x['world_index']==w and x['replicate']==r) for r in range(8)] for w in range(48)]) for c in GRID}
  cell=[]
  for c,m in mats.items():
   world=m.mean(axis=1); boots=np.array([world[idx].mean() for idx in (rng.integers(0,48,48) for _ in range(B))])
   cell.append({'exploration':c,'mean_regret':float(m.mean()),'world_cluster_bootstrap_95pct_ci':ci(boots),'worlds':48,'replicates_per_world':8,'world_level_se':float(world.std(ddof=1)/np.sqrt(48))})
  contrasts=[]
  for a,b in ((.5,float(np.sqrt(2))),(.5,2.0),(float(np.sqrt(2)),2.0)):
   diff=mats[a].mean(axis=1)-mats[b].mean(axis=1); boots=np.array([diff[idx].mean() for idx in (rng.integers(0,48,48) for _ in range(B))])
   contrasts.append({'contrast':f'{a:g} minus {b:g}','mean_paired_world_difference':float(diff.mean()),'world_cluster_bootstrap_95pct_ci':ci(boots),'positive_means_first_higher_regret':True})
  # world-level disagreement rates reconstructed from candidate-level policy maps
  rows=[x for x in d['candidate_records'] if x['depth']==depth and x['reward_model']==model]
  disagreement=[]
  for c in GRID:
   per_world=[]
   for w in range(48):
    # candidate record does not store policy maps; use precomputed overall rates only
    per_world.append(None)
   overall=next(x['mean_pairwise_state_action_disagreement'] for x in d['policy_disagreement'] if x['depth']==depth and x['reward_model']==model and x['exploration']==c)
   disagreement.append({'exploration':c,'overall_pairwise_state_action_disagreement':overall,'note':'world-level correlation unavailable because policy maps are not serialized in the compact candidate records'})
  output.append({'depth':depth,'reward_model':model,'coefficient_summaries':cell,'paired_world_contrasts':contrasts,'policy_disagreement':disagreement})
 result={'experiment':'uct_nested_precision_inference_v6_37','classification':'development-only world-cluster bootstrap; no coefficient selection; not confirmatory','source':'uct_nested_precision_audit_v6_37.json','bootstrap':{'draws':B,'seed':SEED,'resampling_unit':'48 independent latent worlds; within-world replicates averaged before cluster resampling'},'conditions':output,'limitations':['Intervals are exploratory and unadjusted for multiple coefficient/condition comparisons.','Search replicates are averaged within world; inference targets the mean over sampled latent worlds.','The policy maps were not serialized in v6.37, so world-level regret/disagreement correlation cannot be estimated from this release.','Exact latent-world policy regret is an offline diagnostic, not an online observable.']}
 (root/'results/dev/uct_nested_precision_inference_v6_37.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
if __name__=='__main__': main()
