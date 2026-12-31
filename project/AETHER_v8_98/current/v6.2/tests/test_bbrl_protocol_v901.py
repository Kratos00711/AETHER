import sys, json
import pytest
from aether_v6.bbrl_protocol_v901 import (build_offline_argv,build_decompress_argv,build_experiment_argv,make_condition_order,make_seed_ledger,run_condition_plan)

def test_offline_bfs3_builder_uses_manual_flags():
    a=build_offline_argv('DDS',seed=1,agent='BFS3Agent',params={'K':1,'C':2,'D':15},distribution='prior.dat',output='agent.dat')
    assert a[:5]==['DDS','--offline_learning','--seed','1','--agent'] and '--K' in a and '--C' in a and '--D' in a

def test_offline_beb_builder():
    a=build_offline_argv('DDS',seed=2,agent='BEBAgent',params={'beta':1.0},distribution='p.dat',output='a.dat')
    assert a[a.index('--agent')+1]=='BEBAgent' and a[a.index('--beta')+1]=='1.0'

def test_offline_rejects_missing_or_extra_params():
    with pytest.raises(ValueError): build_offline_argv('DDS',seed=1,agent='BFS3Agent',params={'K':1},distribution='p',output='o')

def test_offline_rejects_negative_seed():
    with pytest.raises(ValueError): build_offline_argv('DDS',seed=-1,agent='RandomAgent',params={},distribution='p',output='o')

def test_decompress_builder_appends_suffix():
    assert build_decompress_argv('Z','agent.dat')==['Z','--decompress','agent.dat.zz']

def test_decompress_builder_preserves_suffix():
    assert build_decompress_argv('Z','agent.dat.zz')[-1]=='agent.dat.zz'

def test_experiment_builder_has_safe_simulations_and_threads():
    a=build_experiment_argv('DDS',seed=5,experiment_file='e.zz',agent='BFS3Agent',agent_file='a',params={'K':1,'C':2,'D':15},output='r',threads=1)
    assert '--safe_simulations' in a and a[a.index('--n_threads')+1]=='1'

def test_experiment_builder_rejects_zero_threads():
    with pytest.raises(ValueError): build_experiment_argv('D',seed=1,experiment_file='e',agent='A',agent_file='a',params={},output='o',threads=0)

def test_condition_order_reproducible():
    cs=[{'condition_id':x} for x in 'abcdef']
    assert make_condition_order(cs,order_seed=77)==make_condition_order(cs,order_seed=77)

def test_condition_order_changes_with_seed():
    cs=[{'condition_id':x} for x in 'abcdefghij']
    assert make_condition_order(cs,order_seed=1)!=make_condition_order(cs,order_seed=2)

def test_seed_ledger_stable_and_distinct_streams():
    cs=[{'condition_id':'A'},{'condition_id':'B'}]
    x=make_seed_ledger(cs,master_seed=99)
    assert x==make_seed_ledger(cs,master_seed=99)
    assert x[0]['offline_seed']!=x[0]['run_seed'] and x[0]['offline_seed']!=x[1]['offline_seed']

def test_condition_plan_executes_and_persists_summary(tmp_path):
    cs=[{'condition_id':'smoke','phases':[{'name':'phase','argv':[sys.executable,'-c',"print('ok')"]}]}]
    r=run_condition_plan(cs,master_seed=1,order_seed=2,total_budget_seconds=5,output_dir=tmp_path)
    assert r['analysis_admission']=='eligible_for_downstream_validation_only'
    assert json.loads((tmp_path/'CONDITION_PLAN_SUMMARY.json').read_text())['condition_order']==['smoke']

def test_condition_plan_rejects_empty_phases(tmp_path):
    cs=[{'condition_id':'empty','phases':[]}]
    r=run_condition_plan(cs,master_seed=1,order_seed=2,total_budget_seconds=5,output_dir=tmp_path)
    assert r['analysis_admission']=='rejected'

def test_condition_plan_stops_after_timed_out_phase(tmp_path):
    cs=[{'condition_id':'timeout','phases':[{'name':'slow','argv':[sys.executable,'-c','import time; time.sleep(1)']} , {'name':'must_not_run','argv':[sys.executable,'-c','print(1)']}]}]
    r=run_condition_plan(cs,master_seed=4,order_seed=4,total_budget_seconds=.08,output_dir=tmp_path)
    assert r['analysis_admission']=='rejected'
    assert len(r['condition_records'][0]['phase_records'])==1

def test_seed_ledger_rejects_duplicate_ids():
    with pytest.raises(ValueError): make_seed_ledger([{'condition_id':'x'},{'condition_id':'x'}],master_seed=1)

def test_order_rejects_duplicate_ids():
    with pytest.raises(ValueError): make_condition_order([{'condition_id':'x'},{'condition_id':'x'}],order_seed=1)
