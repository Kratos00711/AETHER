#!/usr/bin/env python3
"""Local, workload-scoped native-counter timing calibration (v7.46)."""
from __future__ import annotations
import hashlib, json, os, platform, statistics, sys, time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from aether_v6.bandit_baselines import posterior_samples
from aether_v6.voc import GaussianBanditTree
from aether_v6.arena import StatefulSpec
from aether_v6.bamcp import bamcp_search
from aether_v6.bmps import exact_meta_dp

REPEATS=11
BATCH_CALLS=5

def timed(fn):
    t0=time.perf_counter_ns(); count=fn(); elapsed=time.perf_counter_ns()-t0
    return elapsed/1e9, int(count)

def main():
    a=np.array([2.,3.,4.]); b=np.array([3.,2.,5.])
    tree=GaussianBanditTree(((0,1),(2,)),(0.2,0.3,0.1),(0.5,0.4,0.6),0.25)
    spec=StatefulSpec('calibration_toy',3,((2.,2.),(2.,2.)),probe_batch_size=1)
    records={}
    workloads={
      'bmps_posterior_arm_draws': ('posterior_samples(n=256,k=3)', lambda: (posterior_samples(a,b,n=256,seed=11), 256*3)[1]),
      'voc_leaf_computations': ('GaussianBanditTree.voc(static,samples=512)', lambda: (tree.voc(0,'static',samples=512,seed=11),1)[1]),
      'bamcp_root_simulations': ('bamcp_search(simulations=8,remaining=3)', lambda: (bamcp_search(spec,(0.,)*4,0,3,simulations=8,seed=11),8)[1]),
      'exact_dp_memoized_states': ('exact_meta_dp(k=2,horizon=4)', lambda: exact_meta_dp(a[:2],b[:2],0.02,4)['states']),
    }
    for unit,(description,fn) in workloads.items():
        # Warm the code path, then time fixed batches to reduce timer quantization.
        fn()
        samples=[]; counts=[]
        for r in range(REPEATS):
            t0=time.perf_counter_ns(); count=0
            for _ in range(BATCH_CALLS): count += int(fn())
            elapsed=(time.perf_counter_ns()-t0)/1e9
            samples.append(elapsed/count); counts.append(count)
        med=statistics.median(samples)
        deviations=[abs(x-med) for x in samples]
        mad=statistics.median(deviations)
        records[unit]={'workload':description,'native_count_per_call':counts[0],
          'seconds_per_native_unit_median':med,'seconds_per_native_unit_mad':mad,
          'replicates':REPEATS,'calls_per_replicate':BATCH_CALLS,'raw_seconds_per_native_unit':samples}
    hw={'platform':platform.platform(),'machine':platform.machine(),'processor':platform.processor(),
        'python':platform.python_version(),'numpy':np.__version__,'cpu_count':os.cpu_count()}
    hwfp=hashlib.sha256(json.dumps(hw,sort_keys=True).encode()).hexdigest()
    workload={'scope':'fixed microbenchmarks; one process; no concurrent load guarantee',
      'repeats':REPEATS,'units':{k:v['workload'] for k,v in records.items()}}
    wfp=hashlib.sha256(json.dumps(workload,sort_keys=True).encode()).hexdigest()
    payload={'schema':'aether.local-native-work-calibration.v1','calibration_id':'v7.46-local-2026-12-05',
      'reference_unit':'seconds','hardware':hw,'hardware_fingerprint':hwfp,
      'workload':workload,'workload_fingerprint':wfp,'measurements':records,
      'limitations':['local diagnostic only','not a cross-hardware calibration','not a universal algorithm-work equivalence',
       'native units retain distinct semantics','no confirmatory or benchmark evaluation was run']}
    # Factors are local seconds per native counter unit, suitable only for this
    # exact hardware/workload fingerprint and engineering budget diagnostics.
    payload['conversion_factors_seconds_per_native_unit']={k:v['seconds_per_native_unit_median'] for k,v in records.items()}
    canonical=json.dumps(payload,sort_keys=True,separators=(',',':')).encode()
    payload['calibration_manifest_sha256']=hashlib.sha256(canonical).hexdigest()
    out=ROOT/'diagnostics'/'LOCAL_NATIVE_WORK_CALIBRATION_v746.json'
    out.write_text(json.dumps(payload,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'output':str(out),'hardware_fingerprint':hwfp,'workload_fingerprint':wfp,
      'measurements':payload['conversion_factors_seconds_per_native_unit'],'manifest_sha256':payload['calibration_manifest_sha256']},indent=2))
if __name__=='__main__': main()
