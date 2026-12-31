"""v6.48 grouped-CV audit: does peer disagreement add held-out predictive value?

Reanalyses the verified v6.44 development checkpoint set. Worlds, not runs, are
assigned to folds to prevent within-world leakage. No new UCT searches are run.
"""
from pathlib import Path
import sys, json, hashlib, importlib.util
import numpy as np
from collections import defaultdict
PKG=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PKG/'src'))

def main():
    spec=importlib.util.spec_from_file_location('v647',PKG/'experiments/uct_oracle_action_quality_audit_v647.py')
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    manifest,candidates,policies=m.verify_and_load()
    records,maxerr,mismatch_total=m.build_records(candidates,policies)
    # Grouped 5-fold CV; folds are assigned by world, never by individual run.
    BOOT=2000; RNG_SEED=6482026
    condition_rows=defaultdict(list)
    for r in records:
        condition_rows[(r['depth'],r['reward_model'],r['exploration'])].append(r)

    def design(rows, names):
        return np.array([[float(r[n]) for n in names] for r in rows],float)
    def fit_predict(train,test,features):
        Xtr=design(train,features); Xte=design(test,features)
        mu=Xtr.mean(0); sd=Xtr.std(0); sd[sd<1e-12]=1.0
        Xtr=(Xtr-mu)/sd; Xte=(Xte-mu)/sd
        ytr=np.array([r['mean_oracle_action_mismatch_fraction'] for r in train])
        # Intercept + standardized predictors; OLS, no outcome clipping.
        A=np.column_stack([np.ones(len(Xtr)),Xtr]); B=np.column_stack([np.ones(len(Xte)),Xte])
        beta=np.linalg.lstsq(A,ytr,rcond=None)[0]
        return B@beta
    results=[]
    for ci,(key,rows) in enumerate(sorted(condition_rows.items())):
        d,model,c=key
        worlds=sorted({r['world_index'] for r in rows})
        if len(worlds)!=96 or len(rows)!=96*8: raise ValueError((key,len(worlds),len(rows)))
        rng=np.random.default_rng(RNG_SEED+ci)
        perm=np.array(worlds)[rng.permutation(len(worlds))]
        folds=np.array_split(perm,5)
        base=['tree_nodes_total','search_wall_seconds','mean_visited_state_fraction']
        plus=base+['mean_peer_disagreement']
        pred_base={}; pred_plus={}; truth={}
        for fold in folds:
            test_worlds=set(int(x) for x in fold)
            train=[r for r in rows if r['world_index'] not in test_worlds]
            test=[r for r in rows if r['world_index'] in test_worlds]
            pb=fit_predict(train,test,base); pp=fit_predict(train,test,plus)
            for r,a,b in zip(test,pb,pp):
                k=(r['world_index'],r['replicate'])
                pred_base[k]=float(a); pred_plus[k]=float(b); truth[k]=float(r['mean_oracle_action_mismatch_fraction'])
        keys=sorted(truth)
        y=np.array([truth[k] for k in keys]); pb=np.array([pred_base[k] for k in keys]); pp=np.array([pred_plus[k] for k in keys])
        rmse_b=float(np.sqrt(np.mean((y-pb)**2))); rmse_p=float(np.sqrt(np.mean((y-pp)**2)))
        mae_b=float(np.mean(np.abs(y-pb))); mae_p=float(np.mean(np.abs(y-pp)))
        ss=float(np.sum((y-y.mean())**2)); r2b=float(1-np.sum((y-pb)**2)/ss); r2p=float(1-np.sum((y-pp)**2)/ss)
        # Paired cluster bootstrap over held-out worlds for RMSE improvement.
        world_ids=np.array(worlds); idx={w:np.array([i for i,k in enumerate(keys) if k[0]==w],int) for w in worlds}
        brng=np.random.default_rng(RNG_SEED+1000+ci); deltas=[]
        for _ in range(BOOT):
            chosen=brng.choice(world_ids,size=len(world_ids),replace=True)
            ii=np.concatenate([idx[int(w)] for w in chosen])
            deltas.append(float(np.sqrt(np.mean((y[ii]-pb[ii])**2))-np.sqrt(np.mean((y[ii]-pp[ii])**2))))
        lo,hi=np.quantile(deltas,[.025,.975])
        results.append({'depth':d,'reward_model':model,'exploration':c,'n_worlds':96,'n_runs':768,'folds':5,
          'baseline_features':base,'extended_features':plus,'heldout_rmse_baseline':rmse_b,'heldout_rmse_plus_disagreement':rmse_p,
          'heldout_mae_baseline':mae_b,'heldout_mae_plus_disagreement':mae_p,'heldout_r2_baseline':r2b,'heldout_r2_plus_disagreement':r2p,
          'rmse_improvement_baseline_minus_extended':rmse_b-rmse_p,'rmse_improvement_cluster_bootstrap_95_interval':[float(lo),float(hi)],
          'interpretation':'positive RMSE improvement means peer disagreement improves held-out prediction beyond tree-node count, sampling time, and visited-state coverage'})
        print(d,model,c,'rmse',round(rmse_b,6),round(rmse_p,6),'delta',round(rmse_b-rmse_p,6),'CI',round(lo,6),round(hi,6),flush=True)
    out={'experiment':'uct_disagreement_incremental_predictive_value_v6_48',
     'classification':'secondary grouped cross-validation reanalysis of verified v6.44 development data; no new search runs or seeds',
     'source_checkpoint_manifest_sha256':hashlib.sha256((PKG/'results/dev/uct_v6_44_checkpoints/manifest.json').read_bytes()).hexdigest(),
     'design':{'worlds_per_condition':96,'runs_per_world_coefficient':8,'conditions':12,'grouped_cv_folds':5,'fold_assignment':'deterministic world-level split; all runs from a world remain in one fold','bootstrap_draws':BOOT,'bootstrap_unit':'world cluster','outcome':'visited-state oracle action mismatch fraction','baseline_predictors':['tree_nodes_total','search_wall_seconds','mean_visited_state_fraction'],'incremental_predictor':'mean_peer_disagreement','model':'OLS with training-fold standardization; intercept; no clipping', 'exploration_grid_frozen':[0.5,float(np.sqrt(2)),2.0]},
     'validation':{'checkpoint_units':1152,'checkpoint_hashes_verified':True,'candidate_records':len(candidates),'policy_maps':len(policies),'run_level_records':len(records),'max_bellman_identity_error':maxerr,'all_cv_predictions_out_of_world':True},
     'condition_results':results,
     'limitations':['This is not an independent replication; it reuses v6.44 worlds and policy maps.','The outcome uses privileged latent-world oracle labels.','Action-value gaps were not logged consistently and are excluded, not imputed.','Only linear OLS predictive comparison is tested; no model selection on held-out folds.','Bootstrap intervals are exploratory across 12 cells and are not multiplicity-adjusted.','Predictive association does not establish causality or utility of an intervention.']}
    outpath=PKG/'results/dev/uct_disagreement_predictive_value_v6_48.json'; outpath.write_text(json.dumps(out,indent=2)+'\n')
    print('WROTE',outpath)


if __name__ == "__main__":
    main()
