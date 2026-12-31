"""Parent-enforced process deadline for complete method executions."""
from __future__ import annotations
import multiprocessing as mp
import time

def _worker(q,fn,args,kwargs):
    try: q.put((True,fn(*args,**kwargs)))
    except BaseException as e: q.put((False,(type(e).__name__,str(e))))

def run_with_deadline(fn,*args,timeout_ms:float,kwargs=None,start_method='spawn'):
    """Run the entire supplied callable in a child and terminate at timeout.

    The timed interval includes process start, imports performed by fn, setup,
    computation, environment stepping, scoring, and result serialization.
    """
    if timeout_ms<=0: raise ValueError('timeout_ms must be positive')
    ctx=mp.get_context(start_method); q=ctx.Queue(maxsize=1); p=ctx.Process(target=_worker,args=(q,fn,args,kwargs or {}))
    t0=time.perf_counter_ns(); p.start(); p.join(timeout_ms/1000)
    timed_out=p.is_alive()
    if timed_out:
        p.terminate(); p.join()
        if p.is_alive() and hasattr(p,'kill'):
            p.kill(); p.join()
        result=None; error=None
    else:
        elapsed=(time.perf_counter_ns()-t0)/1e6
        try:
            # A multiprocessing.Queue feeder can deliver its final bytes just
            # after the child exits. A bounded wait avoids a false missing-
            # result error while keeping serialization/IPC inside the timer.
            ok, payload = q.get(timeout=1.0)
        except Exception:
            ok, payload = False, ('MissingResult', 'worker exited without result')
        result=payload if ok else None; error=None if ok else payload
    elapsed=(time.perf_counter_ns()-t0)/1e6
    q.close()
    return {'result':result,'error':error,'timeout':timed_out,'elapsed_ms':elapsed,
            'exitcode':p.exitcode,'timeout_ms':float(timeout_ms)}
