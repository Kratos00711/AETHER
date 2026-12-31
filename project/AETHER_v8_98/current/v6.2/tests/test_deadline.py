import time

from aether_v6.deadline import run_with_deadline


def _quick(x):
    return x * x


def _slow():
    time.sleep(0.2)
    return 1


def _raises():
    raise ValueError("expected worker failure")


def test_process_deadline_returns_result():
    # spawn startup is part of the measured interval. This is a smoke-test
    # allowance, not the scientific H4 deadline threshold.
    r = run_with_deadline(_quick, 7, timeout_ms=15000)
    assert not r["timeout"]
    assert r["error"] is None
    assert r["result"] == 49
    assert r["elapsed_ms"] > 0


def test_process_deadline_terminates_slow_worker():
    r = run_with_deadline(_slow, timeout_ms=20)
    assert r["timeout"]
    assert r["result"] is None


def test_worker_exception_is_returned_as_error():
    r = run_with_deadline(_raises, timeout_ms=15000)
    assert not r["timeout"]
    assert r["result"] is None
    assert r["error"][0] == "ValueError"
    assert "expected worker failure" in r["error"][1]


def test_h4_wrapper_times_full_episode_and_returns_fallback():
    from aether_v6.arena import StatefulSpec
    from aether_v6.evaluation import evaluate_episode_deadline

    spec = StatefulSpec(
        "deadline", horizon=2, priors=((2.0, 2.0), (2.0, 2.0))
    )
    r = evaluate_episode_deadline(
        spec, 99, "b1", timeout_ms=15000, fallback_reward=-1.0
    )
    assert not r["timeout"]
    assert not r["fallback_used"]
    assert isinstance(r["reward"], float)
