"""Coverage sensitivity and multiplicity-aware inference for v6.44 data.

Uses the already verified v6.44 run-level records. No new seeds, no retuning.
Primary estimand: within-world standardized disagreement coefficient in the
predeclared v6.44 effort-adjusted model (tree nodes + wall-clock time).
Multiplicity: paired-world cluster bootstrap max-|t| across 12 condition cells.
Sensitivity: add coverage where it varies; omit wall time; add coverage to
base model. Constant within-world covariates are omitted explicitly.
"""
from __future__ import annotations
import json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
INPUT=ROOT/'results/dev/uct_effort_adjusted_replication_v6_44.json'
OUTPUT=ROOT/'results/dev/uct_coverage_multiplicity_sensitivity_v6_45.json'
BOOT=2000
SEED=6452026
GRID=(0.5,float(np.sqrt(2.0)),2.0)
MODELS=('correlated_gaussian','uncorrelated_uniform')
DEPTHS=(3,4)
RUNS=8
PRIMARY_COVARS=('tree_nodes_total','search_wall_seconds')


def load_records():
    d=json.loads(INPUT.read_text())
    if d.get('experiment')!='uct_effort_adjusted_replication_v6_44':
        raise ValueError('Unexpected source experiment')
    rows=d.get('run_level_records',[])
    if len(rows)!=9216: raise ValueError(f'Expected 9216 run rows, got {len(rows)}')
    expected={(dep,m,c,w,r) for dep in DEPTHS for m in MODELS for c in GRID for w in range(96) for r in range(RUNS)}
    observed={(x['depth'],x['reward_model'],float(x['exploration']),x['world_index'],x['replicate']) for x in rows}
    if observed!=expected: raise ValueError(f'Run design mismatch: missing={len(expected-observed)}, extra={len(observed-expected)}')
    return d,rows


def build_cells(rows):
    g=defaultdict(dict)
    for r in rows:
        key=(r['depth'],r['reward_model'],float(r['exploration']))
        g[key].setdefault(r['world_index'],[]).append(r)
    cells={}
    for key,worlds in g.items():
        if len(worlds)!=96: raise ValueError(f'{key}: expected 96 worlds')
        arr=[]
        for w in range(96):
            rr=sorted(worlds[w],key=lambda z:z['replicate'])
            if len(rr)!=RUNS or [x['replicate'] for x in rr]!=list(range(RUNS)):
                raise ValueError(f'{key} world {w}: incomplete replicates')
            arr.append(np.array([[x['mean_four_candidate_regret'],x['leave_one_run_out_common_visited_disagreement'],x['tree_nodes_total'],x['search_wall_seconds'],x['mean_visited_state_fraction'],x['mean_tree_simulations']] for x in rr],float))
        cells[key]=np.stack(arr)
    return cells


def design(blocks,covars, fixed_scales=None):
    # blocks: [world, run, 6]; demean all variables within each world.
    # column order: y, disagreement, tree_nodes, wall_time, coverage, simulations
    idx={'tree_nodes_total':2,'search_wall_seconds':3,'mean_visited_state_fraction':4,'mean_tree_simulations':5}
    names=['disagreement']+list(covars)
    cols=[1]+[idx[x] for x in covars]
    centered=blocks-blocks.mean(axis=1,keepdims=True)
    raw=centered[:,:,cols].reshape(-1,len(cols))
    y=centered[:,:,0].reshape(-1)
    if fixed_scales is None:
        scales=raw.std(axis=0,ddof=0)
    else: scales=np.asarray(fixed_scales,float)
    active=np.flatnonzero(scales>=1e-12)
    dropped=[names[i] for i in range(len(names)) if i not in active]
    if 0 not in active: raise ValueError('No within-world disagreement variation')
    X=raw[:,active]/scales[active]
    return y,X,[names[i] for i in active],scales,dropped


def fit_blocks(blocks,covars,scales=None):
    y,X,names,scales,dropped=design(blocks,covars,scales)
    beta,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    if rank!=X.shape[1]: raise ValueError(f'Rank deficient design {rank}/{X.shape[1]}')
    return float(beta[names.index('disagreement')]),scales,dropped


def cell_sensitivity(cells):
    out=[]
    for key,blocks in sorted(cells.items()):
        primary,scales0,drop0=fit_blocks(blocks,PRIMARY_COVARS)
        # Add coverage to the existing effort-adjusted model. If coverage has no
        # within-world variation, it is omitted and the output says so.
        cov,scales1,drop1=fit_blocks(blocks,PRIMARY_COVARS+('mean_visited_state_fraction',))
        no_time,_,drop2=fit_blocks(blocks,('tree_nodes_total',))
        coverage_only,_,drop3=fit_blocks(blocks,('mean_visited_state_fraction',))
        out.append({'depth':key[0],'reward_model':key[1],'exploration':key[2],
                    'primary_disagreement_beta':primary,
                    'coverage_adjusted_beta':cov,
                    'coverage_adjusted_dropped_covariates':drop1,
                    'coverage_adjusted_delta':cov-primary,
                    'without_wall_time_beta':no_time,
                    'coverage_only_adjusted_beta':coverage_only,
                    'primary_dropped_covariates':drop0})
    return out


def paired_cluster_bootstrap(cells, n_boot=BOOT, seed=SEED):
    keys=sorted(cells)
    # Fix standardization scales at the observed sample, matching v6.44.
    observed={k:fit_blocks(cells[k],PRIMARY_COVARS) for k in keys}
    betas=np.array([observed[k][0] for k in keys])
    scales={k:observed[k][1] for k in keys}
    rng=np.random.default_rng(seed)
    draws=np.empty((n_boot,len(keys)),float)
    # Pair resampled world indices across all three c values within each
    # depth x reward-model stratum; do not independently break paired worlds.
    strata=[(d,m) for d in DEPTHS for m in MODELS]
    bykey={k:cells[k] for k in keys}
    for b in range(n_boot):
        sampled={}
        for d,m in strata:
            nworlds=bykey[(d,m,GRID[0])].shape[0]
            wi=rng.integers(0,nworlds,size=nworlds)
            for c in GRID:
                k=(d,m,c)
                sampled[k]=bykey[k][wi]
        for j,k in enumerate(keys):
            draws[b,j]=fit_blocks(sampled[k],PRIMARY_COVARS,scales[k])[0]
    se=draws.std(axis=0,ddof=1)
    if np.any(se<=0): raise RuntimeError('Degenerate bootstrap standard error')
    tdev=(draws-betas[None,:])/se[None,:]
    maxabs=np.max(np.abs(tdev),axis=1)
    crit=float(np.quantile(maxabs,.95,method='higher'))
    simultaneous=[]; marginal=[]
    for j,k in enumerate(keys):
        simultaneous.append({'depth':k[0],'reward_model':k[1],'exploration':k[2],
                             'beta':float(betas[j]),'bootstrap_se':float(se[j]),
                             'simultaneous_95_interval':[float(betas[j]-crit*se[j]),float(betas[j]+crit*se[j])],
                             'marginal_percentile_95_interval':[float(np.quantile(draws[:,j],.025)),float(np.quantile(draws[:,j],.975))]})
        # Single-step maxT adjusted two-sided p-value for H0 beta=0.
        t_obs=abs(betas[j]/se[j])
        p_adj=(1+int(np.sum(maxabs>=t_obs)))/(n_boot+1)
        marginal.append({'depth':k[0],'reward_model':k[1],'exploration':k[2],
                         'observed_t':float(betas[j]/se[j]),'maxT_adjusted_p':float(p_adj)})
    return {'method':'paired-world cluster bootstrap max-|t|; 95% family-wise simultaneous intervals across 12 cells',
            'n_bootstrap':n_boot,'seed':seed,'maxT_critical_value':crit,
            'family': '12 disagreement coefficients (4 depth x reward strata x 3 frozen exploration values)',
            'paired_world_resampling':'within each depth x reward-model stratum, one 96-world index sample is shared across all three exploration coefficients',
            'simultaneous_intervals':simultaneous,'maxT_adjusted_tests':marginal}


def main():
    source,rows=load_records(); cells=build_cells(rows)
    sens=cell_sensitivity(cells)
    mult=paired_cluster_bootstrap(cells)
    coverage_var={}
    for k,b in cells.items():
        centered=b[:,:,4]-b[:,:,4].mean(axis=1,keepdims=True)
        coverage_var[str(k)]={'worlds_with_within_world_coverage_variation':int(np.sum(np.std(centered,axis=1)>1e-12)),
                              'mean_within_world_coverage_sd':float(np.mean(np.std(centered,axis=1)))}
    out={'experiment':'uct_coverage_multiplicity_sensitivity_v6_45',
         'classification':'secondary development-data sensitivity analysis on verified v6.44 data; not independent replication or confirmatory',
         'source_file':'results/dev/uct_effort_adjusted_replication_v6_44.json',
         'source_experiment':source['experiment'],'source_design':source['design'],
         'records_verified':len(rows),'conditions':len(cells),
         'sensitivity_models':{'primary':'within-world standardized disagreement + tree nodes + wall time',
                               'coverage_adjusted':'primary plus visited-state fraction; zero-within-world-variation terms omitted',
                               'without_wall_time':'disagreement + tree nodes',
                               'coverage_only':'disagreement + visited-state fraction'},
         'coverage_variation_diagnostics':coverage_var,
         'condition_sensitivity':sens,'multiplicity_adjusted_inference':mult,
         'limitations':['reanalysis of v6.44 data, not independent replication',
                        'all analyses observational; no causal interpretation',
                        'bootstrap maxT controls family-wise error for the 12 coefficient tests under the paired-world cluster resampling scheme, but does not correct model misspecification',
                        'coverage is near ceiling in many cells; sensitivity adjustment may have limited identifying variation',
                        'wall-clock timing is hardware/runtime dependent',
                        'does not establish Gaussian posterior calibration or algorithm superiority']}
    OUTPUT.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'output':str(OUTPUT),'sensitivity':sens,'maxT_critical':mult['maxT_critical_value'],
                      'adjusted_p_values':[x['maxT_adjusted_p'] for x in mult['maxT_adjusted_tests']]},indent=2))

if __name__=='__main__': main()
