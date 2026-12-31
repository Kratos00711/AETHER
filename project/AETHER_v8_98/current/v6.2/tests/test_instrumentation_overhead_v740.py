import pytest
from aether_v6.instrumentation_overhead_v740 import benchmark_instrumentation_overhead, calibrate_clock

def test_overhead_benchmark_reports_diagnostic_without_subtraction():
    out=benchmark_instrumentation_overhead(lambda: None,warmups=2,repetitions=20,batches=3)
    assert out['schema']=='aether.instrumentation-overhead.v1'
    assert out['direct_per_call']['n']==3
    assert out['wrapped_per_call']['n']==3
    assert 'no_runtime_subtraction' in out['interpretation']

def test_clock_calibration():
    out=calibrate_clock(samples=100)
    assert out['samples']==100
    assert out['median_delta_ns']>=0

def test_rejects_underpowered_benchmark():
    with pytest.raises(ValueError): benchmark_instrumentation_overhead(lambda:None,repetitions=5)
