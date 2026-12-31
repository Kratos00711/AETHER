import pytest
from aether_v6.pipeline_assembly_v678 import PhaseEvent
from aether_v6.phase_trace_archive_v739 import export_phase_trace, validate_phase_trace_archive, validate_aggregation_identity, archive_sha256

def event(i,start,end):
    return PhaseEvent(i,'inference',start,end,end-start,'completed','perf_counter',1e-9,0.001,1234)

def test_export_validate_and_digest_roundtrip():
    archive=export_phase_trace([event(0,0.1,0.2),event(1,0.3,0.4)],run_id='r1',method_id='ids',pipeline_id='p1')
    assert len(validate_phase_trace_archive(archive))==2
    assert len(archive_sha256(archive))==64

def test_trace_rejects_tampering_and_identity_mismatch():
    archive=export_phase_trace([event(0,0.1,0.2)],run_id='r1',method_id='ids',pipeline_id='p1')
    changed=dict(archive); changed['method_id']='kg'
    with pytest.raises(ValueError): validate_phase_trace_archive(changed,expected_method_id='ids')
    changed=dict(archive); changed['events']=[dict(archive['events'][0],duration_seconds=0.2)]
    with pytest.raises(ValueError): validate_phase_trace_archive(changed)

def test_aggregation_requires_identical_run_method_pipeline():
    a=export_phase_trace([event(0,0.1,0.2)],run_id='r',method_id='ids',pipeline_id='p')
    b=export_phase_trace([event(0,0.1,0.2)],run_id='r',method_id='ids',pipeline_id='p')
    assert validate_aggregation_identity([a,b])==('r','ids','p')
    c=export_phase_trace([event(0,0.1,0.2)],run_id='other',method_id='ids',pipeline_id='p')
    with pytest.raises(ValueError): validate_aggregation_identity([a,c])
