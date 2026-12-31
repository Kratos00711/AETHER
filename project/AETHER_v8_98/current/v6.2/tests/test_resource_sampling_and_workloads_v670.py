import hashlib, sys
from pathlib import Path
import pytest
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_resource_accounting_v664 import ResourceRecord, ResourceCaps, audit_matched_comparison
from aether_v6.isolated_resource_harness_v669 import run_isolated_command, measure_isolated_command
from aether_v6.resource_sampling_v670 import ProcessTreeSampler
from aether_v6.baseline_workload_instrumentation_v670 import measure_voc_run, measure_bamcp_search, measure_uct_search

H1=hashlib.sha256(b"v670-seeds").hexdigest(); H2=hashlib.sha256(b"v670-worlds").hexdigest()
CTX=ExecutionContext("toy-condition","equal_wallclock","toy-block",H1,H2,"same-cpu","same-python",31)


def test_process_sampler_reports_unavailable_without_gpu_request():
    s=ProcessTreeSampler(); s.sample(__import__('os').getpid())
    assert s.samples==1
    # psutil is optional; if present the sampled root should be measurable.
    if s._psutil is not None: assert s.peak_rss_bytes>0
    assert s.peak_gpu_memory_bytes is None
    s.close()


def test_isolated_sampler_records_process_tree_peak_and_gpu_missing(tmp_path):
    code="import time; x=bytearray(12*1024*1024); time.sleep(.12); print('ok')"
    r=run_isolated_command([sys.executable,"-c",code],output_dir=tmp_path,sample_interval_seconds=.01)
    assert r.succeeded and r.sampler_samples>=1
    assert r.peak_rss_bytes and r.peak_rss_bytes>0
    assert r.peak_gpu_memory_bytes is None
    assert r.rss_measurement_method in {"psutil_sampled_process_tree_sum","unavailable"}


def test_measure_isolated_resource_record_includes_sampled_gpu_when_present(tmp_path):
    r,rec=measure_isolated_command([sys.executable,"-c","print('ok')"],context=CTX,
        output_dir=tmp_path,method_id="toy",phase="inference")
    assert r.succeeded and rec.peak_rss_bytes and rec.peak_gpu_memory_bytes is None


def test_voc_adapter_keeps_native_computation_unit():
    from aether_v6.voc import GaussianBanditTree
    tree=GaussianBanditTree([[0,1]],[.2,.8],[.2,.2],.1)
    result,rec=measure_voc_run(tree,2,context=CTX,kind="static",samples=32,seed=31)
    assert rec.inference_actions==result["computations_used"]
    assert rec.native_work_unit=="voc_leaf_computations"
    assert rec.native_work_count==result["computations_used"]
    assert rec.test_episodes is None and rec.search_simulations is None


def test_bamcp_adapter_reports_simulations_and_nodes():
    from aether_v6.arena import StatefulSpec
    spec=StatefulSpec("toy",3,((1.0,1.0),(1.0,1.0)))
    counts=(0,0,0,0)
    (action,diag),rec=measure_bamcp_search(spec,counts,0,2,context=CTX,simulations=8)
    assert rec.search_simulations==8 and rec.search_nodes_expanded==diag["expanded_nodes"]
    assert rec.native_work_unit=="bamcp_root_simulations" and rec.native_work_count==8
    assert rec.inference_actions is None and rec.test_episodes is None


class TinyMDP:
    def actions(self,s): return (0,1) if s<2 else ()
    def transitions(self,s,a): return [(1.0,float(a),s+1)]
    def terminal_value(self,s): return 0.0


def test_uct_adapter_reports_native_search_units():
    result,rec=measure_uct_search(TinyMDP(),0,2,context=CTX,simulations=12)
    assert rec.search_simulations==result.simulations==12
    assert rec.search_nodes_expanded==result.expanded_nodes
    assert rec.native_work_unit=="finite_horizon_uct_simulations" and rec.native_work_count==12
    assert rec.inference_actions is None


def _parity_record(method, *, wall=1.0, rss=1000, nodes=10):
    unit = {"voc": "voc_leaf_computations", "bamcp": "bamcp_root_simulations",
            "uct": "finite_horizon_uct_simulations"}[method]
    return ResourceRecord(method_id={"voc":"voc_static", "bamcp":"bamcp_root_sampled_uct",
        "uct":"finite_horizon_uct"}[method],condition_id="c",budget_mode="equal_wallclock",
        test_seed_block="block",test_seed_manifest_sha256=H1,evaluation_world_manifest_sha256=H2,
        hardware_fingerprint="hw",software_fingerprint="sw",test_episodes=10,
        search_simulations=20 if method != "voc" else None,
        search_nodes_expanded=nodes if method != "voc" else None,
        inference_actions=20 if method == "voc" else None,
        native_work_unit=unit,native_work_count=20,
        end_to_end_wall_seconds=wall,inference_seconds=wall,cpu_seconds=.5,peak_rss_bytes=rss,
        cpu_measurement_method="psutil_sampled_process_tree_cpu",
        rss_measurement_method="psutil_sampled_process_tree_sum").validate()


def test_synthetic_cross_method_parity_accepts_common_resources_without_scalarizing_native_units():
    records=[_parity_record("voc"),_parity_record("bamcp",nodes=12),_parity_record("uct",nodes=14)]
    out=audit_matched_comparison(records,required_fields=["end_to_end_wall_seconds","cpu_seconds","peak_rss_bytes"],
        caps=ResourceCaps(end_to_end_wall_seconds=2.0))
    assert out["eligible"]
    assert len(set(out["native_work_units"].values())) == 3


def test_synthetic_cross_method_parity_rejects_missing_resource_measurement():
    a=_parity_record("voc")
    b=ResourceRecord(**{**_parity_record("bamcp").as_dict(),"peak_rss_bytes":None}).validate()
    out=audit_matched_comparison([a,b],required_fields=["end_to_end_wall_seconds","cpu_seconds","peak_rss_bytes"],
        caps=ResourceCaps(end_to_end_wall_seconds=2.0))
    assert not out["eligible"] and out["missing_measurements"]["bamcp_root_sampled_uct"]==["peak_rss_bytes"]


def test_native_counter_fields_cannot_be_required_across_different_units():
    records=[_parity_record("voc"),_parity_record("bamcp"),_parity_record("uct")]
    for native_field in ("search_simulations", "native_work_count"):
        with pytest.raises(ValueError,match="native work units differ"):
            audit_matched_comparison(records,required_fields=[native_field],
                caps=ResourceCaps(end_to_end_wall_seconds=2.0))


def test_known_native_count_must_match_adapter_counter():
    with pytest.raises(ValueError,match="native_work_count must match"):
        ResourceRecord(method_id="voc_static",condition_id="c",budget_mode="equal_wallclock",
            test_seed_block="b",test_seed_manifest_sha256=H1,evaluation_world_manifest_sha256=H2,
            hardware_fingerprint="h",software_fingerprint="s",inference_actions=10,
            native_work_unit="voc_leaf_computations",native_work_count=9).validate()


def test_heterogeneous_native_units_reject_method_specific_counter_caps():
    records=[_parity_record("voc"),_parity_record("bamcp"),_parity_record("uct")]
    with pytest.raises(ValueError,match="native work units differ"):
        audit_matched_comparison(records,required_fields=[],
            caps=ResourceCaps(end_to_end_wall_seconds=2.0,posterior_mc_draws=1000))


def test_sampler_tracks_process_tree_cpu_when_psutil_available():
    import os, time
    sampler = ProcessTreeSampler()
    sampler.sample(os.getpid())
    if sampler._psutil is not None:
        assert sampler.peak_cpu_seconds is not None
        assert sampler.cpu_method == "psutil_sampled_process_tree_cpu"
    else:
        assert sampler.peak_cpu_seconds is None
        assert sampler.cpu_method == "unavailable"
    sampler.close()
