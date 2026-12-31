import importlib.util
from pathlib import Path
import numpy as np

P=Path(__file__).resolve().parents[1]/'experiments/uct_coverage_multiplicity_sensitivity_v645.py'
spec=importlib.util.spec_from_file_location('v645',P); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def test_design_drops_constant_coverage_and_reports_it():
    rng=np.random.default_rng(1); blocks=rng.normal(size=(8,8,6)); blocks[:,:,4]=1.0; blocks[:,:,2]=3.0; blocks[:,:,5]=32.0
    beta,scales,dropped=m.fit_blocks(blocks,('tree_nodes_total','search_wall_seconds','mean_visited_state_fraction'))
    assert 'mean_visited_state_fraction' in dropped
    assert 'tree_nodes_total' in dropped
    assert np.isfinite(beta)

def test_coverage_adjustment_runs_when_coverage_varies():
    rng=np.random.default_rng(2); blocks=rng.normal(size=(12,8,6)); blocks[:,:,4]=np.clip(.9+.03*rng.normal(size=(12,8)),0,1)
    beta,_,dropped=m.fit_blocks(blocks,('tree_nodes_total','search_wall_seconds','mean_visited_state_fraction'))
    assert np.isfinite(beta)
    assert 'mean_visited_state_fraction' not in dropped

def test_paired_bootstrap_preserves_12_cell_family():
    rng=np.random.default_rng(3); cells={}
    for d in (3,4):
      for model in ('correlated_gaussian','uncorrelated_uniform'):
       for c in (.5,float(np.sqrt(2)),2.):
        b=rng.normal(size=(12,8,6)); b[:,:,0]=.2*b[:,:,1]+rng.normal(scale=.1,size=(12,8)); cells[(d,model,c)]=b
    result=m.paired_cluster_bootstrap(cells,n_boot=60,seed=4)
    assert len(result['simultaneous_intervals'])==12
    assert len(result['maxT_adjusted_tests'])==12
    assert all(0 < x['maxT_adjusted_p'] <= 1 for x in result['maxT_adjusted_tests'])
    assert all(len(x['simultaneous_95_interval'])==2 for x in result['simultaneous_intervals'])
