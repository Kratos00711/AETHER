import pytest
from aether_v6.bayes_rl_bbrl_paired_analysis_v803 import align_paired_records,paired_bootstrap_interval,paired_sign_test

def rows(v): return [{"case_id":"c1","seed":1,"budget":10,"policy_value":v},{"case_id":"c2","seed":2,"budget":10,"policy_value":v+1}]
def test_pairing_and_delta():
    p=align_paired_records(rows(1),rows(2)); assert p["n_pairs"]==2 and p["pairs"][0]["delta"]==1

def test_order_invariant_pair_digest():
    a=align_paired_records(rows(1),rows(2)); b=align_paired_records(list(reversed(rows(1))),list(reversed(rows(2)))); assert a["pair_set_sha256"]==b["pair_set_sha256"]
def test_rejects_unpaired_seed():
    x=rows(2); x[0]["seed"]=9
    with pytest.raises(ValueError): align_paired_records(rows(1),x)
def test_rejects_duplicate_key():
    x=rows(1); x.append(x[0].copy())
    with pytest.raises(ValueError): align_paired_records(x,rows(2))
def test_bootstrap_deterministic():
    p=align_paired_records(rows(1),rows(2)); a=paired_bootstrap_interval(p,resamples=500); b=paired_bootstrap_interval(p,resamples=500); assert a==b

def test_bootstrap_rejects_small_resamples():
    with pytest.raises(ValueError): paired_bootstrap_interval(align_paired_records(rows(1),rows(2)),resamples=10)


def test_exact_sign_test_counts_wins_losses_and_ties():
    ref=[{"case_id":"a","seed":1,"budget":5,"policy_value":1},{"case_id":"b","seed":2,"budget":5,"policy_value":1},{"case_id":"c","seed":3,"budget":5,"policy_value":1}]
    cand=[{"case_id":"a","seed":1,"budget":5,"policy_value":2},{"case_id":"b","seed":2,"budget":5,"policy_value":0},{"case_id":"c","seed":3,"budget":5,"policy_value":1}]
    result=paired_sign_test(align_paired_records(ref,cand)); assert (result["wins"],result["losses"],result["ties"])==(1,1,1); assert result["exact_two_sided_sign_test_p"]==1.0
