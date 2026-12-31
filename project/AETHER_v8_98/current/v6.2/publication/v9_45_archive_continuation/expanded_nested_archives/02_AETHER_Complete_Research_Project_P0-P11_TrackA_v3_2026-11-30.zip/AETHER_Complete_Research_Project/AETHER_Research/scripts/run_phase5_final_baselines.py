from pathlib import Path
import json, time
from triage.experiments.run_phase5_allocator_validation import run
OUT=Path('results/phase5/dev_chunks_final'); OUT.mkdir(parents=True,exist_ok=True)
for n in (4,16,64,256):
    for start in range(0,30,5):
        path=OUT/f'N{n}_s{start}_{start+5}.json'
        if path.exists():
            print('skip existing',path,flush=True); continue
        t=time.perf_counter()
        result=run('configs/phase5/global_allocator.yaml',n_seeds=5,ticks=30,
                   include_decision_log=False,seed_offset=start,agent_counts=[n])
        path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        print('completed',path,'records',len(result['records']),'seconds',round(time.perf_counter()-t,1),
              'runner_sha256',result['metadata']['source_sha256']['run_phase5_allocator_validation.py'],flush=True)
