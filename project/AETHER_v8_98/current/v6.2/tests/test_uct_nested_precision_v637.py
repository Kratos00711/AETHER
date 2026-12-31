import json
from pathlib import Path

def test_v637_nested_experiment_shape_and_frozen_grid():
    root=Path(__file__).resolve().parents[1]
    data=json.loads((root/'results/dev/uct_nested_precision_audit_v6_37.json').read_text())
    assert data['design']['worlds_per_condition']==48
    assert data['design']['independent_search_replicates_per_world']==8
    assert data['design']['exploration_grid']==[0.5, 2**0.5, 2.0]
    assert len(data['candidate_records'])==2*2*48*3*8*4
    assert len(data['world_replicate_records'])==2*2*48*3*8

def test_v637_inference_reports_cluster_resampling_and_all_cells():
    root=Path(__file__).resolve().parents[1]
    data=json.loads((root/'results/dev/uct_nested_precision_inference_v6_37.json').read_text())
    assert data['bootstrap']['draws']==5000
    assert 'worlds' in data['bootstrap']['resampling_unit']
    assert len(data['conditions'])==4
    for cell in data['conditions']:
        assert len(cell['coefficient_summaries'])==3
        assert len(cell['paired_world_contrasts'])==3
        for summary in cell['coefficient_summaries']:
            lo,hi=summary['world_cluster_bootstrap_95pct_ci']
            assert lo <= summary['mean_regret'] <= hi
