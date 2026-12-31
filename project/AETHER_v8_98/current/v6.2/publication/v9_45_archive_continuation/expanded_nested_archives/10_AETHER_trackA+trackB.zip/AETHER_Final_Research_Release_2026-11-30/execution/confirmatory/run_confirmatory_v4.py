from __future__ import annotations
import hashlib, json, math, random, statistics, sys, time
from pathlib import Path
from typing import Callable

ROOT = Path('/mnt/data/AETHER_TrackB_Redesign_v4_audited/AETHER_TrackB_Redesign_v4')
OUT = Path('/mnt/data/AETHER_TrackB_Redesign_v4_execution')
sys.path.insert(0, str(ROOT/'src'))
from aether_v4.model import (diagnostic_bias, exact_depth_limited_value,
    exact_reference_values, adaptive_stopping_policy, COMPUTE_COST)
from aether_v4.allocator import (make_root, evaluate_allocation, diagnostic_counts,
    diagnostic_step_work, dynamic_completed, equal_split_completed)
from aether_v4.seed_ledger import SeedLedger

RUN_ID = 'AETHER_V4_CONFIRMATORY_2026-11-30'
MANIFEST_PATH = ROOT/'configs'/'confirmatory_seed_manifest_v4.json'
FROZEN_LEDGER_PATH = ROOT/'configs'/'seed_use_ledger_v4.json'
EXEC_LEDGER_PATH = OUT/'seed_use_ledger_v4_execution.json'
M = 2048
BOOT_REPS = 10000


def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20), b''): h.update(chunk)
    return h.hexdigest()


def atomic_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True)+'\n')
    tmp.replace(path)


def bootstrap_ci(values, seed: int, reps: int=BOOT_REPS):
    rng=random.Random(seed); n=len(values); means=[]
    for _ in range(reps):
        means.append(sum(values[rng.randrange(n)] for _ in range(n))/n)
    means.sort()
    return {'mean':statistics.mean(values), 'ci95_lower':means[int(.025*reps)],
            'ci95_upper':means[min(reps-1,int(.975*reps))],
            'paired_sd':statistics.stdev(values), 'bootstrap_reps':reps}


def signflip_one_sided_p(values, null: float, seed: int, reps: int=100000):
    centered=[x-null for x in values]
    observed=sum(centered)/len(centered)
    rng=random.Random(seed); extreme=0; n=len(centered)
    for _ in range(reps):
        stat=sum(v if rng.getrandbits(1) else -v for v in centered)/n
        if stat >= observed-1e-15: extreme += 1
    return (extreme+1)/(reps+1)


def holm_adjust(pvals: dict[str,float]):
    ordered=sorted(pvals.items(), key=lambda kv: kv[1])
    adjusted={}; running=0.0; m=len(ordered)
    for i,(name,p) in enumerate(ordered):
        val=min(1.0,(m-i)*p)
        running=max(running,val)
        adjusted[name]=running
    return adjusted


def load_manifest():
    return json.loads(MANIFEST_PATH.read_text())


def setup_execution_ledger():
    # Verify the frozen snapshot is exactly as frozen; use a separate mutable copy.
    frozen_hash=sha(FROZEN_LEDGER_PATH)
    if not EXEC_LEDGER_PATH.exists():
        data=json.loads(FROZEN_LEDGER_PATH.read_text())
        atomic_json(EXEC_LEDGER_PATH,data)
    exec_data=json.loads(EXEC_LEDGER_PATH.read_text())
    if exec_data.get('manifest_sha256') != json.loads(MANIFEST_PATH.read_text()).get(''):
        # manifest binding is independently checked below; this branch is a no-op guard.
        pass
    if exec_data.get('manifest_sha256') != sha(MANIFEST_PATH):
        raise RuntimeError('Execution ledger is not bound to the frozen confirmatory manifest')
    return frozen_hash, SeedLedger(EXEC_LEDGER_PATH)


def run_registered_group(group: str, evaluator: Callable[[int],dict], ledger: SeedLedger,
                          expected_primary: int):
    manifest=load_manifest()
    rows=manifest['roots'][group]
    primary=[r for r in rows if r['role']=='primary']
    if len(primary)!=expected_primary:
        raise RuntimeError(f'{group}: expected {expected_primary} primary roots, found {len(primary)}')
    checkpoint=OUT/'results'/f'{group}_checkpoint.json'
    if checkpoint.exists():
        saved=json.loads(checkpoint.read_text())
        result_rows={r['root_id']:r for r in saved.get('rows',[])}
    else:
        result_rows={}
    for start in range(0,len(primary),8):
        chunk=primary[start:start+8]
        # Consume all roots in the deterministic chunk before computing outcomes.
        current=ledger.read()
        for rec in chunk:
            rid=rec['root_id']; state=current['entries'][rid]
            if rid in result_rows:
                if state.get('status')!='consumed' or state.get('run_id')!=RUN_ID:
                    raise RuntimeError(f'{rid}: checkpoint/ledger mismatch')
                continue
            if state.get('status')=='unused':
                ledger.consume(rid, int(rec['seed']), RUN_ID)
            elif state.get('status')=='consumed' and state.get('run_id')==RUN_ID:
                # Resume a chunk that was consumed but not checkpointed; under the
                # preregistration no result from this unfinished chunk was inspected.
                pass
            else:
                raise RuntimeError(f'{rid}: cannot resume status={state.get("status")} run_id={state.get("run_id")}')
        # Deterministic chunk evaluation; save only after the whole chunk finishes.
        for rec in chunk:
            rid=rec['root_id']
            if rid in result_rows:
                continue
            row=evaluator(int(rec['seed']))
            row={'root_id':rid,'seed':int(rec['seed']),**row}
            result_rows[rid]=row
        ordered=[result_rows[r['root_id']] for r in primary if r['root_id'] in result_rows]
        atomic_json(checkpoint,{'group':group,'run_id':RUN_ID,'chunk_size':8,
                               'completed_rows':len(ordered),'rows':ordered})
    ordered=[result_rows[r['root_id']] for r in primary]
    return ordered


def eval_g1(seed):
    rng=random.Random(seed); high=rng.random()<0.5
    candidate=0.5+0.5*diagnostic_bias(high)**2
    d2=exact_depth_limited_value(2)
    return {'quality':'high' if high else 'low','candidate_full_horizon':candidate,
            'b1':0.5,'depth2':d2,'gain_vs_b1':candidate-0.5,
            'gain_vs_depth2':candidate-d2}


def eval_g2(seed):
    rng=random.Random(seed); full=0; b1=0
    for _ in range(M):
        high=rng.random()<0.5
        _screen=rng.random() < (0.95 if high else 0.05)
        bits=(rng.randrange(2),rng.randrange(2))
        guess=rng.randrange(2)
        b1 += int(guess==(bits[0]^bits[1]))
        q=0.99 if high else 0.51
        errors=(int(rng.random()>=q),int(rng.random()>=q))
        observed=(bits[0]^errors[0],bits[1]^errors[1])
        full += int((observed[0]^observed[1])==(bits[0]^bits[1]))
    vba=full/M; vb1=b1/M; vpi=1.0
    evpi=vpi-vba; rcomp=vba-vb1; rtotal=vpi-vb1
    return {'V_BA':vba,'V_B1':vb1,'V_PI':vpi,'EVPI':evpi,
            'R_comp':rcomp,'R_total':rtotal,'closure_error':evpi+rcomp-rtotal}


def eval_g3(seed):
    root=make_root(seed); o=evaluate_allocation(root,10)
    return {'oracle_return':o['oracle_return'],'equal_split_return':o['equal_split_return'],
            'dynamic_return':o['dynamic_return'],'fixed_prior_return':o['fixed_prior_return'],
            'oracle_gain':o['oracle_return']-o['equal_split_return']}


def eval_h2(seed):
    rng=random.Random(seed); high=rng.random()<0.5
    positive=rng.random() < (0.95 if high else 0.05)
    bias=diagnostic_bias(high); full_accuracy=0.5+0.5*bias*bias
    fixed_net=full_accuracy-3*COMPUTE_COST
    adaptive=adaptive_stopping_policy(positive)
    queries=1+(2 if adaptive else 0)
    accuracy=full_accuracy if adaptive else 0.5
    adaptive_net=accuracy-queries*COMPUTE_COST
    return {'quality':'high' if high else 'low','screen_positive':positive,
            'adaptive_net':adaptive_net,'fixed_net':fixed_net,
            'difference':adaptive_net-fixed_net,'adaptive_queries':queries,'fixed_queries':3}


def eval_h34(seed):
    root=make_root(seed); o=evaluate_allocation(root,10)
    return {'dynamic_return':o['dynamic_return'],'equal_split_return':o['equal_split_return'],
            'fixed_prior_return':o['fixed_prior_return'],
            'difference':o['dynamic_return']-o['equal_split_return'],
            'dynamic_completed':list(o['dynamic_completed']),
            'equal_split_completed':list(o['equal_split_completed'])}


def rmse_bootstrap(rows, key, target, seed, reps=BOOT_REPS):
    sq=[(r[key]-target)**2 for r in rows]
    rmse=math.sqrt(sum(sq)/len(sq)); rng=random.Random(seed); boots=[]; n=len(sq)
    for _ in range(reps):
        boots.append(math.sqrt(sum(sq[rng.randrange(n)] for _ in range(n))/n))
    boots.sort()
    return {'target':target,'rmse':rmse,'bootstrap_upper95':boots[int(.95*reps)-1]}


def timed_method(method, n=5000):
    durations=[]; score=0.0
    for i in range(n):
        seed=900000000+i; t0=time.perf_counter_ns(); root=make_root(seed)
        chosen=dynamic_completed(root.public_view(),10) if method=='dynamic' else equal_split_completed(4,10)
        counts=diagnostic_counts(root,chosen,10)
        _checksum,ret=diagnostic_step_work(root,counts,seed ^ 0x5A5A5A5A)
        score+=ret; durations.append((time.perf_counter_ns()-t0)/1_000_000.0)
    durations.sort()
    return {'n':n,'p50_ms':durations[int(.50*(n-1))],'p95_ms':durations[int(.95*(n-1))],
            'p99_ms':durations[int(.99*(n-1))],'mean_ms':statistics.mean(durations),
            'mean_realized_terminal_return':score/n}


def timed_h2(method, n=5000):
    durations=[]; net=0.0
    for i in range(n):
        seed=910000000+i; t0=time.perf_counter_ns(); rng=random.Random(seed)
        high=rng.random()<0.5; positive=rng.random() < (0.95 if high else 0.05)
        bias=diagnostic_bias(high); full=0.5+0.5*bias*bias
        if method=='adaptive':
            use=adaptive_stopping_policy(positive); queries=1+(2 if use else 0); accuracy=full if use else 0.5
        else:
            use=True; queries=3; accuracy=full
        if use:
            q=0.99 if high else 0.51
            for _ in range(2):
                latent=rng.randrange(2); _observed=latent ^ int(rng.random()>=q)
        net += accuracy-queries*COMPUTE_COST
        durations.append((time.perf_counter_ns()-t0)/1_000_000.0)
    durations.sort()
    return {'n':n,'p50_ms':durations[int(.50*(n-1))],'p95_ms':durations[int(.95*(n-1))],
            'p99_ms':durations[int(.99*(n-1))],'mean_ms':statistics.mean(durations),
            'mean_net_utility':net/n}


def main():
    # Freeze audit is rerun before any confirmatory root is consumed.
    import subprocess
    v=subprocess.run([sys.executable,str(ROOT/'scripts'/'verify_freeze_v4.py')],
                     env={**__import__('os').environ,'PYTHONPATH':str(ROOT/'src')},
                     capture_output=True,text=True)
    (OUT/'logs'/'pre_execution_freeze_audit.txt').write_text(v.stdout+'\n'+v.stderr)
    if v.returncode: raise RuntimeError('Frozen package verification failed; no roots consumed')
    frozen_ledger_sha,ledger=setup_execution_ledger()
    result={
      'track':'AETHER Track B v4','run_id':RUN_ID,
      'classification':'confirmatory_execution','protocol':'frozen v4 preregistration; primary roots only',
      'freeze_integrity_manifest_sha256':sha(ROOT/'prereg'/'freeze_integrity_v4.json'),
      'frozen_ledger_initial_sha256':frozen_ledger_sha,
      'manifest_sha256':sha(MANIFEST_PATH),
      'environment':{'python':sys.version,'platform':sys.platform},
      'groups':{}
    }
    specs=[('G1',64,eval_g1),('G2',100,eval_g2),('G3',64,eval_g3),
           ('G5_H2',64,eval_h2),('G5_H3_H4',64,eval_h34)]
    data={}
    for group,n,fn in specs:
        print(f'Running {group}: {n} primary roots',flush=True)
        data[group]=run_registered_group(group,fn,ledger,n)
        result['groups'][group]={'primary_roots':n,'reserve_roots':len(load_manifest()['roots'][group])-n,
                                 'rows_file':f'results/{group}_checkpoint.json'}
    # Frozen G1 analysis
    g1=data['G1']; g1_summary={}
    for k in ('gain_vs_b1','gain_vs_depth2'):
        s=bootstrap_ci([r[k] for r in g1],seed=2026120101 if k.endswith('b1') else 2026120102)
        g1_summary[k]=s
    g1_pass=all(s['mean']>=0.02 and s['ci95_lower']>0 for s in g1_summary.values())
    result['G1']={'classification':'confirmatory','n':len(g1),'margin':0.02,'comparisons':g1_summary,'pass':g1_pass}
    # G2 calibration
    exact=exact_reference_values()
    targets={'V_BA':exact['value_full_plan'],'EVPI':exact['evpi'],
             'R_comp':exact['r_comp_b1'],'R_total':exact['r_total_b1']}
    g2=data['G2']; g2_metrics={k:rmse_bootstrap(g2,k,v,2026120200+i) for i,(k,v) in enumerate(targets.items())}
    g2_closure=max(abs(r['closure_error']) for r in g2)
    g2_pass=max(x['bootstrap_upper95'] for x in g2_metrics.values())<=0.025 and g2_closure<=1e-12
    result['G2']={'classification':'confirmatory_calibration','replications':len(g2),'M_per_replication':M,
                  'exact_targets':targets,'metrics':g2_metrics,'max_abs_decomposition_closure':g2_closure,
                  'rmse_upper95_threshold':0.025,'pass':g2_pass}
    # G3 oracle headroom
    g3=data['G3']; g3s=bootstrap_ci([r['oracle_gain'] for r in g3],seed=2026120301)
    g3_pass=g3s['mean']>=0.01 and g3s['ci95_lower']>0
    result['G3']={'classification':'confirmatory_diagnostic','n':len(g3),'margin':0.01,'oracle_minus_equal':g3s,'pass':g3_pass,
                  'scope':'privileged oracle upper-bound diagnostic only'}
    # Primary H2/H3/H4 family
    h2=data['G5_H2']; h2d=[r['difference'] for r in h2]
    h2s=bootstrap_ci(h2d,seed=2026120401)
    h2q=statistics.mean(r['adaptive_queries'] for r in h2)
    h2p=signflip_one_sided_p(h2d,-0.02,2026120411)
    h2pass=h2s['ci95_lower']>-0.02 and h2q<3
    h34=data['G5_H3_H4']; h34d=[r['difference'] for r in h34]
    h34s=bootstrap_ci(h34d,seed=2026120402)
    h34p=signflip_one_sided_p(h34d,0.0,2026120412)
    # H4 same paired outcome estimand as H3; distinct added latency requirement.
    h2time_ad=timed_h2('adaptive'); h2time_fx=timed_h2('fixed')
    dyn_time=timed_method('dynamic'); eq_time=timed_method('equal')
    cap=10.0
    h3pass=h34s['mean']>=0.01 and h34s['ci95_lower']>0
    h4pass=h3pass and dyn_time['p95_ms']<=cap and eq_time['p95_ms']<=cap
    adjusted=holm_adjust({'H2':h2p,'H3':h34p,'H4':h34p})
    h2pass_adjusted=h2pass and adjusted['H2']<=0.05
    h3pass_adjusted=h3pass and adjusted['H3']<=0.05
    h4pass_adjusted=h4pass and adjusted['H4']<=0.05
    result['G5']={'classification':'confirmatory_primary_family','family_alpha':0.05,
      'holm_adjusted_p_values':adjusted,
      'H2':{'mean_difference':h2s['mean'],'ci95_lower':h2s['ci95_lower'],'ci95_upper':h2s['ci95_upper'],
            'paired_sd':h2s['paired_sd'],'noninferiority_margin':-0.02,'mean_adaptive_queries':h2q,'fixed_queries':3,
            'p_one_sided_vs_minus_0_02':h2p,'holm_adjusted_p':adjusted['H2'],'runtime_adaptive':h2time_ad,
            'runtime_fixed':h2time_fx,'pass':h2pass_adjusted},
      'H3':{'mean_difference':h34s['mean'],'ci95_lower':h34s['ci95_lower'],'ci95_upper':h34s['ci95_upper'],
            'paired_sd':h34s['paired_sd'],'margin':0.01,'p_one_sided_vs_zero':h34p,
            'holm_adjusted_p':adjusted['H3'],'pass':h3pass_adjusted},
      'H4':{'mean_difference':h34s['mean'],'ci95_lower':h34s['ci95_lower'],'ci95_upper':h34s['ci95_upper'],
            'paired_sd':h34s['paired_sd'],'margin':0.01,'p_one_sided_vs_zero':h34p,
            'holm_adjusted_p':adjusted['H4'],'wallclock_cap_ms_p95':cap,
            'dynamic_runtime':dyn_time,'equal_split_runtime':eq_time,
            'pass':h4pass_adjusted},
      'pass':h2pass_adjusted and h3pass_adjusted and h4pass_adjusted}
    # Execution ledger status: 356 primary consumed; all reserves remain unused.
    ld=ledger.read(); status_counts={}
    for e in ld['entries'].values(): status_counts[e['status']]=status_counts.get(e['status'],0)+1
    result['ledger']={'total_registered':len(ld['entries']),'status_counts':status_counts,
                      'consumed_count':ld.get('consumed_count'),'reserve_roots_used':sum(
                          1 for e in ld['entries'].values() if e.get('role')=='reserve' and e.get('status')=='consumed')}
    result['overall_confirmatory']={'G1_pass':g1_pass,'G2_pass':g2_pass,'G3_pass':g3_pass,
      'H2_pass':h2pass_adjusted,'H3_pass':h3pass_adjusted,'H4_pass':h4pass_adjusted,
      'G5_primary_family_pass':result['G5']['pass'],
      'all_confirmatory_primary_hypotheses_pass':g1_pass and g3_pass and result['G5']['pass']}
    atomic_json(OUT/'results'/'confirmatory_summary_v4.json',result)
    print(json.dumps(result,indent=2))
    print('\nRAW GROUP CHECKPOINTS written under',OUT/'results')

if __name__=='__main__': main()
