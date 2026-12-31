#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
for start in 36 37 38 39; do
  (
    PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -u - <<PY > "/mnt/data/AETHER_P5_work/N256_tail_${start}.log" 2>&1
import json,time
from pathlib import Path
from triage.experiments.run_phase5_allocator_validation import run
start=${start}; t=time.perf_counter()
r=run('configs/phase5/global_allocator.yaml',n_seeds=1,ticks=30,include_decision_log=False,seed_offset=start,agent_counts=[256])
p=Path(f'results/phase5/dev_chunks_final/N256_s{start}_{start+1}.json')
p.write_text(json.dumps(r,indent=2)+'\\n')
print('completed',p,'records',len(r['records']),'seconds',round(time.perf_counter()-t,1),'runner_sha256',r['metadata']['source_sha256']['run_phase5_allocator_validation.py'],flush=True)
PY
  ) &
done
wait
