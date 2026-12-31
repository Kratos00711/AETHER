import time
from aether_v6.deadline import run_with_deadline

def _quick(x): return x*x
def _slow(): time.sleep(.2); return 1

def test_process_deadline_returns_result():
    r=run_with_deadline(_quick,7,timeout_ms=3000)
    assert not r['timeout'] and r['result']==49 and r['elapsed_ms']>0

def test_process_deadline_terminates_slow_worker():
    r=run_with_deadline(_slow,timeout_ms=20)
    assert r['timeout'] and r['result'] is None

def test_h4_wrapper_times_full_episode_and_returns_fallback():
    from aether_v6.arena import StatefulSpec
    from aether_v6.evaluation import evaluate_episode_deadline
    spec=StatefulSpec('deadline',horizon=2,priors=((2.,2.),(2.,2.)))
    r=evaluate_episode_deadline(spec,99,'b1',timeout_ms=3000,fallback_reward=-1.0)
    assert not r['timeout'] and not r['fallback_used']
    assert isinstance(r['reward'],float)
