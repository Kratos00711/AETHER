import hashlib
import pytest
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.pipeline_assembly_v678 import PipelineRecorder, phase_event_trace_digest

def ctx():
 h=lambda s:hashlib.sha256(s.encode()).hexdigest()
 return ExecutionContext("c","equal_simulation","heldout",h("seeds"),h("world"),"hw","sw",7)

def test_phase_recorder_emits_ordered_events_and_digest():
 r=PipelineRecorder(method_id="test",context=ctx())
 r.run_phase("setup",lambda:None,test_episodes=1)
 r.run_phase("inference",lambda:42)
 out=r.finish(required_phases=("setup","inference"),required_resource_fields=("end_to_end_wall_seconds",))
 assert [e.invocation_index for e in out.phase_events]==[0,1]
 assert [e.status for e in out.phase_events]==["completed","completed"]
 assert out.phase_event_trace_sha256==phase_event_trace_digest(out.phase_events)
 assert out.record.phase_event_trace_sha256==out.phase_event_trace_sha256
 assert out.phase_events[0].monotonic_clock=="perf_counter"
 from aether_v6.isolated_family_runner_v706 import _make_worker_result_envelope, _decode_worker_result_envelope
 envelope=_make_worker_result_envelope({"ok":True},out.record)
 _, record_data=_decode_worker_result_envelope(envelope)
 assert record_data["phase_event_trace_sha256"]==out.phase_event_trace_sha256

def test_phase_recorder_retains_failure_event():
 r=PipelineRecorder(method_id="test",context=ctx())
 with pytest.raises(RuntimeError): r.run_phase("training",lambda:(_ for _ in ()).throw(RuntimeError("boom")))
 assert len(r.phase_events)==1
 assert r.phase_events[0].status=="failed"
 assert r.phase_events[0].exception_type=="RuntimeError"


def test_resource_record_rejects_malformed_phase_trace_even_with_recomputed_digest():
 import json
 from dataclasses import replace
 r=PipelineRecorder(method_id="test",context=ctx())
 r.run_phase("inference",lambda:1)
 out=r.finish(required_phases=("inference",),single_phase_count_fields=(),required_resource_fields=("end_to_end_wall_seconds",))
 events=json.loads(out.record.phase_event_trace_json)
 events[0]["invocation_index"]=3
 canonical=json.dumps(events,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
 digest=hashlib.sha256(canonical).hexdigest()
 with pytest.raises(ValueError,match="contiguous and ordered"):
  replace(out.record,phase_event_trace_json=canonical.decode(),phase_event_trace_sha256=digest).validate()
