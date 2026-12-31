"""Reproducible BBRL condition planning and bounded execution helpers (v9.01)."""
from __future__ import annotations
import hashlib, json, random, time
from pathlib import Path
from typing import Mapping, Sequence
from aether_v6.bbrl_budget_pipeline_v900 import run_bbrl_pipeline

SCHEMA = 'aether.bbrl_protocol.v901'

def sha256(path: str | Path) -> str:
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def build_offline_argv(binary, *, seed, agent, params: Mapping, distribution, output):
    if not isinstance(seed,int) or seed<0: raise ValueError('seed must be a non-negative integer')
    if agent not in {'BFS3Agent','BEBAgent','SBOSSAgent','BAMCPAgent','RandomAgent'}: raise ValueError('unsupported registered agent')
    required={'BFS3Agent':{'K','C','D'},'BEBAgent':{'beta'},'SBOSSAgent':{'epsilon','delta'},'BAMCPAgent':{'K','D'},'RandomAgent':set()}[agent]
    if set(params)!=required: raise ValueError(f'{agent} requires exactly {sorted(required)}')
    argv=[str(binary),'--offline_learning','--seed',str(seed),'--agent',agent]
    for k in sorted(params): argv += ['--'+k,str(params[k])]
    return argv+['--mdp_distribution','DirMultiDistribution','--mdp_distribution_file',str(distribution),'--compress_output','--output',str(output)]

def build_decompress_argv(zlib_binary, compressed_path):
    p=Path(str(compressed_path))
    if not str(p).endswith('.zz'): p=Path(str(p)+'.zz')
    return [str(zlib_binary),'--decompress',str(p)]

def build_experiment_argv(binary, *, seed, experiment_file, agent, agent_file, params, output, threads=1):
    if not isinstance(seed,int) or seed<0: raise ValueError('seed must be non-negative')
    if not isinstance(threads,int) or threads<1: raise ValueError('threads must be positive')
    argv=[str(binary),'--run_experiment','--seed',str(seed),'--experiment','--experiment_file',str(experiment_file),'--agent',agent,'--agent_file',str(agent_file)]
    for k in sorted(params): argv += ['--'+k,str(params[k])]
    return argv+['--n_threads',str(threads),'--compress_output','--safe_simulations','--refresh_frequency','60','--backup_frequency','900','--output',str(output)]

def make_condition_order(conditions: Sequence[Mapping], *, order_seed: int) -> list[dict]:
    if not isinstance(order_seed,int) or order_seed<0: raise ValueError('order_seed must be non-negative')
    items=[dict(c) for c in conditions]
    ids=[x.get('condition_id') for x in items]
    if any(not isinstance(x,str) or not x for x in ids) or len(set(ids))!=len(ids): raise ValueError('condition_id values must be unique non-empty strings')
    random.Random(order_seed).shuffle(items)
    return items

def make_seed_ledger(conditions: Sequence[Mapping], *, master_seed: int) -> list[dict]:
    if not isinstance(master_seed,int) or master_seed<0: raise ValueError('master_seed must be non-negative')
    ids=[c.get('condition_id') for c in conditions]
    if len(ids)!=len(set(ids)) or any(not isinstance(x,str) or not x for x in ids): raise ValueError('condition ids must be unique strings')
    ledger=[]
    for i,c in enumerate(conditions):
        digest=hashlib.sha256(f'{master_seed}:{c["condition_id"]}'.encode()).digest()
        offline=int.from_bytes(digest[:4],'big') & 0x7fffffff
        run=int.from_bytes(digest[4:8],'big') & 0x7fffffff
        ledger.append({'condition_id':c['condition_id'],'master_seed':master_seed,'offline_seed':offline,'run_seed':run})
    return ledger

def run_condition_plan(conditions, *, master_seed, order_seed, total_budget_seconds, output_dir, cwd=None):
    """Execute declared phase lists in randomized order under a total wall cap.

    Each condition contains condition_id and phases (normal v900 phase records).
    Remaining total budget is passed as each next phase's cap; the v900 runner
    remains the per-phase watchdog. Results after total cap are never admitted.
    """
    if not (0.01 <= float(total_budget_seconds) <= 86400): raise ValueError('total budget out of range')
    ordered=make_condition_order(conditions,order_seed=order_seed)
    ledger=make_seed_ledger(ordered,master_seed=master_seed)
    root=Path(output_dir); root.mkdir(parents=True,exist_ok=True)
    started=time.monotonic(); records=[]; admitted=True
    for idx,c in enumerate(ordered):
        elapsed=time.monotonic()-started; remaining=float(total_budget_seconds)-elapsed
        if remaining<=0:
            admitted=False; records.append({'condition_id':c['condition_id'],'status':'not_started_total_budget_exhausted'}); break
        phases=c.get('phases',[])
        if not phases:
            admitted=False; records.append({'condition_id':c['condition_id'],'status':'rejected_empty_phase_plan'}); break
        phase_records=[]; condition_valid=True
        for phase_index, phase in enumerate(phases):
            remaining=float(total_budget_seconds)-(time.monotonic()-started)
            if remaining<=0:
                condition_valid=False
                phase_records.append({'phase_name':phase.get('name'),'status':'not_started_total_budget_exhausted'})
                break
            q=dict(phase); q['budget_seconds']=min(float(q.get('budget_seconds',remaining)),remaining)
            phase_result=run_bbrl_pipeline([q],output_dir=root/c['condition_id']/f'phase_{phase_index:02d}',cwd=cwd,default_budget_seconds=remaining)
            phase_records.append(phase_result)
            if not phase_result['pipeline_valid']:
                condition_valid=False
                break
        records.append({'condition_id':c['condition_id'],'status':'valid' if condition_valid and len(phase_records)==len(phases) else 'invalid','phase_records':phase_records})
        if not (condition_valid and len(phase_records)==len(phases)):
            admitted=False; break
    valid=admitted and len(records)==len(ordered) and all(x['status']=='valid' for x in records)
    result={'schema':SCHEMA,'master_seed':master_seed,'order_seed':order_seed,'total_budget_seconds':float(total_budget_seconds),'elapsed_wall_seconds':round(time.monotonic()-started,6),'condition_order':[x['condition_id'] for x in ordered],'seed_ledger':ledger,'condition_records':records,'all_conditions_completed':len(records)==len(ordered),'analysis_admission':'eligible_for_downstream_validation_only' if valid else 'rejected'}
    (root/'CONDITION_PLAN_SUMMARY.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
