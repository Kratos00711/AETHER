import pytest
from aether_v6.bbrl_compute_accounting_v906 import ResourceRecord, bfs3_configured_structure, comparison_admission


def rec(algorithm="BEBAgent", **kw):
    base = dict(condition_id="cond-001", algorithm=algorithm, wall_seconds=2.0, cpu_seconds=1.5,
                sampled_peak_rss_bytes=1000, rss_samples=10, cpu_method="psutil_process_tree",
                rss_method="psutil_sampled_process_tree_sum", episodes=30, decisions=300)
    base.update(kw)
    return ResourceRecord(**base)


def test_valid_external_resources(): rec().validate()
def test_reject_negative_wall():
    with pytest.raises(ValueError): rec(wall_seconds=-1).validate()
def test_reject_nan_cpu():
    with pytest.raises(ValueError): rec(cpu_seconds=float("nan")).validate()
def test_reject_bool_wall():
    with pytest.raises(ValueError): rec(wall_seconds=True).validate()
def test_reject_negative_rss():
    with pytest.raises(ValueError): rec(sampled_peak_rss_bytes=-1).validate()
def test_reject_bool_samples():
    with pytest.raises(ValueError): rec(rss_samples=True).validate()
def test_reject_rss_without_samples():
    with pytest.raises(ValueError): rec(rss_samples=0).validate()
def test_reject_bad_hash():
    with pytest.raises(ValueError): rec(input_sha256="bad").validate()
def test_reject_counter_metadata_without_value():
    with pytest.raises(ValueError): rec(native_work_counter_name="rollouts").validate()
def test_counter_requires_scope():
    with pytest.raises(ValueError): rec(native_work_counter=12, native_work_counter_name="rollouts").validate()
def test_counter_scope_required():
    with pytest.raises(ValueError): rec(native_work_counter=12, native_work_counter_name="rollouts", native_work_counter_scope="").validate()
def test_normalization_per_episode_and_decision():
    x=rec().normalized(); assert x["wall_seconds_per_episode"] == pytest.approx(2/30); assert x["cpu_seconds_per_decision"] == pytest.approx(1.5/300)
def test_missing_denominator_stays_null():
    assert rec(episodes=None).normalized()["wall_seconds_per_episode"] is None
def test_bfs3_structure_k1c2():
    x=bfs3_configured_structure(K=1,C=2,D=15,actions=3); assert x["N_rollouts_per_FSSS"] == 1; assert x["rollout_steps_upper_bound_per_decision"] == 90; assert "not_measured" in x["status"]
def test_bfs3_structure_integer_floor(): assert bfs3_configured_structure(K=10,C=3,D=5,actions=2)["N_rollouts_per_FSSS"] == 3
def test_bfs3_reject_zero():
    with pytest.raises(ValueError): bfs3_configured_structure(K=0,C=1,D=1,actions=1)
def test_bfs3_reject_bool():
    with pytest.raises(ValueError): bfs3_configured_structure(K=True,C=1,D=1,actions=1)
def test_no_shared_counter_rejects_compute_normalization():
    x=comparison_admission([rec("BEBAgent"),rec("BFS3Agent",condition_id="cond-002")]); assert x["compute_normalized_comparison"] == "REJECTED_NO_SHARED_NATIVE_WORK_COUNTER"
def test_matching_named_scoped_counter_admitted():
    a=rec(native_work_counter=10,native_work_counter_name="simulations",native_work_counter_scope="planning"); b=rec("BFS3Agent",condition_id="cond-002",native_work_counter=20,native_work_counter_name="simulations",native_work_counter_scope="planning"); assert comparison_admission([a,b])["shared_native_work_counter"]
def test_different_scopes_rejected():
    a=rec(native_work_counter=10,native_work_counter_name="simulations",native_work_counter_scope="planning"); b=rec("BFS3Agent",condition_id="cond-002",native_work_counter=20,native_work_counter_name="simulations",native_work_counter_scope="all"); assert not comparison_admission([a,b])["shared_native_work_counter"]
def test_partial_wall_cpu_marks_partial():
    x=comparison_admission([rec(cpu_seconds=None)]); assert x["external_resource_comparison"] == "partial_or_unavailable"
def test_empty_records_rejected():
    with pytest.raises(ValueError): comparison_admission([])
