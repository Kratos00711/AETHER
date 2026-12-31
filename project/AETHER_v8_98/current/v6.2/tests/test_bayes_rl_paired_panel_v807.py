import pytest
from aether_v6.bayes_rl_paired_panel_v807 import holm_adjust,analyze_paired_panel
def rows(vals,extra=0): return [{"case_id":f"c{i}","seed":i,"budget":10,"reward":v,"time":v+extra} for i,v in enumerate(vals)]
def test_holm_monotone_and_capped():
    x=holm_adjust({"a":0.01,"b":0.04,"c":0.03}); assert x["a"]<=x["c"]<=x["b"] and max(x.values())<=1
def test_holm_rejects_bad_p():
    with pytest.raises(ValueError): holm_adjust({"a":1.2})
def test_two_metric_panel():
    r=analyze_paired_panel(rows([1,2,3]),rows([2,3,4]),metrics={"reward":"higher_is_better","time":"lower_is_better"},resamples=200)
    assert set(r["metrics"])=={"reward","time"} and r["confirmatory_claim"] is False
def test_lower_is_better_orientation():
    r=analyze_paired_panel(rows([1,2,3]),rows([2,3,4]),metrics={"time":"lower_is_better"},resamples=200)
    assert r["metrics"]["time"]["mean_effect_positive_is_better"]<0
def test_unpaired_rejected():
    a=rows([1,2]); b=rows([2,3]); b[0]["seed"]=99
    with pytest.raises(ValueError): analyze_paired_panel(a,b,metrics={"reward":"higher_is_better"},resamples=100)
def test_duplicate_pair_rejected():
    a=rows([1,2]); a[1]["case_id"]=a[0]["case_id"]
    with pytest.raises(ValueError): analyze_paired_panel(a,rows([2,3]),metrics={"reward":"higher_is_better"},resamples=100)
def test_direction_required():
    with pytest.raises(ValueError): analyze_paired_panel(rows([1]),rows([2]),metrics={"reward":"up"},resamples=100)
def test_metric_absent_rejected():
    with pytest.raises(ValueError): analyze_paired_panel(rows([1]),rows([2]),metrics={"missing":"higher_is_better"},resamples=100)
def test_bootstrap_reproducible():
    a=analyze_paired_panel(rows([1,2,3]),rows([2,3,4]),metrics={"reward":"higher_is_better"},resamples=500,seed=9)
    b=analyze_paired_panel(rows([1,2,3]),rows([2,3,4]),metrics={"reward":"higher_is_better"},resamples=500,seed=9)
    assert a==b
