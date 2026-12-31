import importlib.util
from pathlib import Path

P=Path(__file__).resolve().parents[1]/'experiments'/'uct_within_world_runlevel_audit_v641.py'
spec=importlib.util.spec_from_file_location('v641',P); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

def test_within_world_center_removes_world_level_shift():
    rows=[]
    for w,shift in enumerate((0.0,10.0)):
        for r in range(4):
            rows.append({'world_index':w,'regret':shift+r,'disagreement':100*shift+2*r})
    x=mod._within_world_center(rows,'regret'); y=mod._within_world_center(rows,'disagreement')
    assert abs(mod._corr(x,y)-1.0)<1e-12

def test_run_metrics_leave_one_out_common_visited():
    cands=[]; maps=[]
    for rep in range(8):
        for leaf in (('0','LEFT'),('0','RIGHT'),('1','LEFT'),('1','RIGHT')):
            cands.append({'depth':3,'reward_model':'m','world_index':0,'exploration':0.5,'replicate':rep,
                          'leaf_key':list(leaf),'policy_regret':float(rep)})
            maps.append({'depth':3,'reward_model':'m','world_index':0,'exploration':0.5,'replicate':rep,
                         'leaf_key':list(leaf),'policy':{'00':'LEFT' if rep%2==0 else 'RIGHT','01':'LEFT'},
                         'visited_state_keys':['00','01']})
    out=mod.build_run_metrics(cands,maps)
    assert len(out)==8
    assert all(r['candidate_leaves_with_common_visited_comparison']==4 for r in out)
    assert all(0 <= r['mean_leave_one_run_out_common_visited_disagreement'] <= 1 for r in out)

def test_cluster_bootstrap_is_reproducible():
    worlds={0:[{'regret_centered':i,'disagreement_centered':i*2} for i in range(8)],
            1:[{'regret_centered':i+1,'disagreement_centered':(i+1)*2} for i in range(8)],
            2:[{'regret_centered':i+2,'disagreement_centered':(i+2)*2} for i in range(8)]}
    a=mod._cluster_bootstrap_corr(worlds,n_boot=100,seed=4)
    b=mod._cluster_bootstrap_corr(worlds,n_boot=100,seed=4)
    assert a==b
