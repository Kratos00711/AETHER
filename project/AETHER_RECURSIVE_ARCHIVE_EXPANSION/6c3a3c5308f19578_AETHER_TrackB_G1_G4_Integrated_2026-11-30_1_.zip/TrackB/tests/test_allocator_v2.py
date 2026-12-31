import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from triage_b.allocator_v2 import feasible_allocations, macro_normalized_return, oracle_allocation
from triage_b.arena_deep_v3 import make_branching_graph_spec

def test_feasible_allocations_respect_shared_budget():
    xs=feasible_allocations((8,16,32),6,96)
    assert len(xs)==76
    assert all(len(x)==6 and sum(x)==96 and set(x)<= {8,16,32} for x in xs)

def test_oracle_allocation_maximizes_declared_normalized_return():
    specs=[make_branching_graph_spec(f'a{i}',layers=(2,2),horizon=4,n_contexts=2,stake=1+i*.1) for i in range(6)]
    vals=[[0.1,0.2,0.35],[0.4,0.45,0.46],[0.1,0.3,0.5],[0.2,0.25,0.3],[0.1,0.4,0.7],[0.2,0.3,0.31]]
    alloc=oracle_allocation(vals,specs,(8,16,32),96)
    assert sum(alloc)==96
    assert macro_normalized_return(vals,alloc,specs)>=macro_normalized_return(vals,(16,)*6,specs)

def test_g3_gate_artifact_meets_preregistered_margin_and_interval():
    import json
    from pathlib import Path
    p=Path(__file__).resolve().parents[1]/'results/trackB/dev/g3_exact_oracle_v2.json'
    d=json.loads(p.read_text())
    assert d['design']['independent_development_roots']==64
    assert d['mean_normalized_regret_reduction']>=d['delta_head']
    assert d['ci95'][0]>0
    assert d['positive_roots']==64
