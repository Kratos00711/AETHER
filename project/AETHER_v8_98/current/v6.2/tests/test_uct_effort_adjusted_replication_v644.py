import importlib.util
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parents[1] / "experiments" / "uct_effort_adjusted_replication_analysis_v644.py"
spec = importlib.util.spec_from_file_location("v644_analysis", P)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def synthetic_records():
    rows=[]
    for world in range(12):
        for rep in range(8):
            disagreement=(rep-3.5)/10 + (world%3)*0.001
            nodes=float(5 + ((rep*3 + world*2) % 7))
            wall=float(0.001 + ((rep*5 + world*3) % 11)*0.00001 + world*0.000001)
            rows.append({
                "world_index":world,
                "mean_four_candidate_regret":10*disagreement + 0.003*nodes + world*0.2,
                "leave_one_run_out_common_visited_disagreement":disagreement,
                "tree_nodes_total":nodes,
                "search_wall_seconds":wall,
            })
    return rows


def test_within_world_centering_removes_world_level_regret_offsets():
    rows=synthetic_records()
    y,X,names,nworlds,dropped,blocks=mod.within_world_matrix(rows)
    assert nworlds==12
    assert len(y)==96
    assert "disagreement" in names
    assert np.allclose(y.reshape(12,8).mean(axis=1),0.0)
    assert np.allclose(X.reshape(12,8,-1).mean(axis=1),0.0)
    assert blocks.shape[0]==12 and blocks.shape[1]==8


def test_effort_adjusted_fit_recovers_positive_within_world_association():
    result=mod.fit(synthetic_records())
    assert result["standardized_coefficients"]["disagreement"] > 0
    assert result["design_rank"]==3


def test_cluster_bootstrap_is_reproducible():
    rows=synthetic_records()
    a=mod.bootstrap_disagreement_coefficient(rows,seed=44,n_boot=100)
    b=mod.bootstrap_disagreement_coefficient(rows,seed=44,n_boot=100)
    assert a==b
    assert a["valid_draws"]==100
    assert a["interval_95"][0] <= a["interval_95"][1]
