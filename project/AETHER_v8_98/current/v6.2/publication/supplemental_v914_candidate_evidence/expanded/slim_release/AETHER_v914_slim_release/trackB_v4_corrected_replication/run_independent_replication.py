from __future__ import annotations
import json, math, os, platform, random, secrets, statistics, sys, time, hashlib
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
from scipy.stats import t as student_t

HERE=Path(__file__).resolve().parent
MANIFEST=HERE/'V9_13_REPLICATION_SEED_MANIFEST.json'
OUT=HERE/'results'; OUT.mkdir(exist_ok=True)
N_BOOT=10000; COST=0.03; QH=.99; QL=.51; SENS=.95; STAKES=(1.0,1.1,.9,1.2)

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def posterior(pos):
    # Prior .5, symmetric screen sensitivity/specificity .95.
    return .95 if pos else .05
def term_acc(p):
    bh=2*QH-1; bl=2*QL-1
    return .5 + .5*(p*bh**2+(1-p)*bl**2)
def inc_value(p): return term_acc(p)-.5
def exact_bellman_after_screen(pos):
    # Independent finite-horizon Bellman recursion: stop is always available;
    # each diagnostic consumes one unit and only the second completes parity.
    p=posterior(pos)
    def V(done, remaining):
        stop=.5 if done<2 else term_acc(p)
        if remaining<=0 or done>=2: return stop
        continue_value=V(done+1,remaining-1)
        return max(stop,continue_value)
    return V(0,2)
def adaptive(pos): return inc_value(posterior(pos)) > 2*COST

def make_manifest():
    counts={'G1':64,'G2':100,'G3':64,'H2':64,'H3_H4':64,'TIMING':5000}
    used=set(); groups={}
    for group,n in counts.items():
        arr=[]
        while len(arr)<n:
            s=secrets.randbits(63)
            if s not in used:
                used.add(s); arr.append(s)
        groups[group]=arr
    data={'classification':'prospective_corrected_independent_replication_seed_manifest',
          'created_utc':datetime.now(timezone.utc).isoformat(),
          'entropy':'secrets.randbits(63) backed by OS cryptographic randomness',
          'protocol_sha256':sha(HERE/'prospective_replication_protocol.md'),
          'counts':counts,'groups':groups,'all_seed_values_unique':len(used)==sum(counts.values()),
          'overlap_between_groups':0}
    MANIFEST.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    return data

def bootstrap(vals,seed):
    a=np.asarray(vals,float); n=len(a); rng=np.random.default_rng(seed)
    reps=rng.integers(0,n,size=(N_BOOT,n))
    means=a[reps].mean(axis=1)
    return {'n':n,'mean':float(a.mean()),'sd':float(a.std(ddof=1)),
            'ci95_percentile':[float(np.quantile(means,.025)),float(np.quantile(means,.975))],
            'bootstrap_reps':N_BOOT}
def ttest_one_sided(vals,null):
    a=np.asarray(vals,float)-null; n=len(a); sd=float(a.std(ddof=1)); se=sd/math.sqrt(n)
    stat=float(a.mean()/se) if se else (math.inf if a.mean()>0 else 0.0)
    p=float(student_t.sf(stat,n-1))
    return {'null':null,'t':stat,'df':n-1,'p_one_sided':p}
def signflip(vals,null,seed,reps=100000):
    a=np.asarray(vals,float)-null; obs=float(a.mean()); rng=np.random.default_rng(seed)
    signs=rng.integers(0,2,size=(reps,len(a)),dtype=np.int8)*2-1
    stats=(signs*a).mean(axis=1)
    return {'null':null,'reps':reps,'p_one_sided_plus_one':float((1+np.count_nonzero(stats>=obs-1e-15))/(reps+1))}
def holm(p):
    order=sorted(p.items(),key=lambda kv:kv[1]); out={}; running=0.; m=len(order)
    for i,(k,v) in enumerate(order):
        running=max(running,min(1.,(m-i)*v)); out[k]=running
    return out

def sample_high_screen(seed):
    r=random.Random(seed); high=r.random()<.5
    pos=r.random() < (SENS if high else 1-SENS)
    return high,pos

def g1(seed):
    high,pos=sample_high_screen(seed)
    # Planner sees only pos; hidden high is retained solely as environment provenance.
    candidate=exact_bellman_after_screen(pos); return {'root_seed':seed,'screen_positive':pos,
      'candidate_expected_accuracy':candidate,'b1':.5,'depth2':.5,
      'gain_vs_b1':candidate-.5,'gain_vs_depth2':candidate-.5,
      'latent_quality_for_audit_only':'high' if high else 'low'}

def g2(seed):
    r=random.Random(seed); full=0; b1=0
    for _ in range(2048):
        high=r.random()<.5
        # Screen is sampled but full-budget plan always continues; its marginal average
        # is integrated out, as required by the fixed full-plan estimand.
        _screen=r.random() < (SENS if high else 1-SENS)
        bits=(r.randrange(2),r.randrange(2)); guess=r.randrange(2)
        b1 += int(guess==(bits[0]^bits[1]))
        q=QH if high else QL
        errors=(int(r.random()>=q),int(r.random()>=q))
        obs=(bits[0]^errors[0],bits[1]^errors[1])
        full += int((obs[0]^obs[1])==(bits[0]^bits[1]))
    vba=full/2048; vb1=b1/2048; evpi=1-vba; rc=vba-vb1; rt=1-vb1
    return {'V_BA':vba,'V_B1':vb1,'V_PI':1.,'EVPI':evpi,'R_comp':rc,'R_total':rt,
            'closure_error':evpi+rc-rt}

def g3root(seed):
    r=random.Random(seed); high=tuple(r.random()<.5 for _ in range(4))
    pos=tuple(r.random() < (SENS if high[i] else 1-SENS) for i in range(4))
    return high,pos

def allocation_choices(pos, signal_weight=.5):
    slots=3; scores=[]
    prior=.5*(.5*(2*QH-1)**2+.5*(2*QL-1)**2)
    for i,(s,stake) in enumerate(zip(pos,STAKES)):
        p=posterior(s); post=.5*(p*(2*QH-1)**2+(1-p)*(2*QL-1)**2)
        scores.append((stake*((1-signal_weight)*prior+signal_weight*post),-i,i))
    dyn=tuple(x[2] for x in sorted(scores,reverse=True)[:slots])
    eq=(0,1) # [2,2,1,1] with deterministic low-ID tie break
    prior_scores=[(stake*prior,-i,i) for i,stake in enumerate(STAKES)]
    fixed=tuple(x[2] for x in sorted(prior_scores,reverse=True)[:slots])
    return dyn,eq,fixed

def returns(high,completed):
    den=sum(STAKES); chosen=set(completed)
    return sum(stake*(.5+(.5*(2*(QH if high[i] else QL)-1)**2 if i in chosen else 0.)) for i,stake in enumerate(STAKES))/den

def oracle(high):
    scores=[(STAKES[i]*.5*(2*(QH if h else QL)-1)**2,-i,i) for i,h in enumerate(high)]
    return tuple(x[2] for x in sorted(scores,reverse=True)[:3])
def g3(seed):
    high,pos=g3root(seed); dy,eq,fx=allocation_choices(pos)
    od=oracle(high)
    return {'root_seed':seed,'dynamic':returns(high,dy),'equal':returns(high,eq),
      'fixed_prior':returns(high,fx),'oracle':returns(high,od),
      'dynamic_minus_equal':returns(high,dy)-returns(high,eq),
      'oracle_minus_equal':returns(high,od)-returns(high,eq),
      'dynamic_completed':list(dy),'equal_completed':list(eq)}

def h2(seed):
    high,pos=sample_high_screen(seed); p=posterior(pos); full=exact_bellman_after_screen(pos)
    use=adaptive(pos); q=3 if use else 1
    ad_acc=full if use else .5
    ad_net=ad_acc-q*COST
    # Fixed budget selected ex ante: evaluate all constant budgets and choose max expected net.
    # 0 queries -> chance .5; 1/2 cannot complete parity; 3 completes diagnostics.
    fixed_candidates={0:.5,1:.5-COST,2:.5-2*COST,3:full-3*COST}
    return {'root_seed':seed,'screen_positive':pos,'posterior_high':p,
      'adaptive_net':ad_net,'fixed3_net':full-3*COST,'difference_vs_fixed3':ad_net-(full-3*COST),
      'adaptive_queries':q,'fixed_queries':3,'adaptive_continues':use,
      'fixed_budget_net_candidates':fixed_candidates,'latent_quality_for_audit_only':'high' if high else 'low'}

def timing_one(seed,method):
    t0=time.perf_counter_ns(); high,pos=g3root(seed)
    dy,eq,_=allocation_choices(pos)
    completed=dy if method=='dynamic' else eq
    # Simulate all 4 project transitions, including environment and terminal scoring.
    r=random.Random(seed ^ 0x5A5A5A5A); checksum=0; total=0.
    chosen=set(completed)
    for i,(h,stake) in enumerate(zip(high,STAKES)):
        rr=random.Random((seed ^ (0x9E3779B97F4A7C15*(i+1))) & ((1<<64)-1))
        bits=(rr.randrange(2),rr.randrange(2)); q=QH if h else QL
        observed=[]
        count=(2 if i in chosen else (1 if method=='equal' else 0))
        for j in range(min(2,count)):
            err=int(rr.random()>=q); val=bits[j]^err; observed.append(val); checksum=((checksum<<1)^val^bits[j])&0xffffffff
        guess=(observed[0]^observed[1]) if len(observed)==2 else rr.randrange(2)
        total += stake*int(guess==(bits[0]^bits[1]))
    elapsed=(time.perf_counter_ns()-t0)/1e6
    return elapsed,total/sum(STAKES),checksum

def main():
    if MANIFEST.exists(): m=json.loads(MANIFEST.read_text())
    else: m=make_manifest()
    assert m['protocol_sha256']==sha(HERE/'prospective_replication_protocol.md')
    seeds=m['groups']; result={'classification':'prospective_corrected_independent_replication',
      'protocol_sha256':m['protocol_sha256'],'seed_manifest_sha256':sha(MANIFEST),
      'environment':{'python':sys.version,'platform':platform.platform(),'numpy':np.__version__},'groups':{}}
    # Generate independent raw data.
    rows={}
    for g,fn in [('G1',g1),('G2',g2),('G3',g3),('H2',h2)]:
        rows[g]=[fn(s) for s in seeds[g]]
        (OUT/f'{g}_raw.json').write_text(json.dumps({'group':g,'rows':rows[g]},indent=2)+'\n')
    # G1: paired root-level comparisons, percentile CI and sign-flip diagnostic.
    for key in ['gain_vs_b1','gain_vs_depth2']:
        vals=[x[key] for x in rows['G1']]
        result['groups'].setdefault('G1',{})[key]={'estimate':bootstrap(vals,13001 if key.endswith('b1') else 13002),
          'test_vs_zero':ttest_one_sided(vals,0),'test_vs_margin':ttest_one_sided(vals,.02),
          'signflip_vs_zero':signflip(vals,0,13003 if key.endswith('b1') else 13004)}
    result['groups']['G1']['pass']=all(result['groups']['G1'][k]['estimate']['mean']>=.02 and result['groups']['G1'][k]['estimate']['ci95_percentile'][0]>0 for k in ['gain_vs_b1','gain_vs_depth2'])
    # G2 calibration.
    targets={'V_BA':.7402,'EVPI':.2598,'R_comp':.2402,'R_total':.5}; metrics={}
    for j,(k,target) in enumerate(targets.items()):
        vals=np.array([r[k] for r in rows['G2']]); sq=(vals-target)**2; rmse=float(np.sqrt(sq.mean()))
        rng=np.random.default_rng(13100+j); idx=rng.integers(0,len(sq),size=(N_BOOT,len(sq)))
        upper=float(np.quantile(np.sqrt(sq[idx].mean(axis=1)),.95))
        metrics[k]={'target':target,'rmse':rmse,'bootstrap_upper95':upper}
    closure=max(abs(r['closure_error']) for r in rows['G2'])
    result['groups']['G2']={'replications':len(rows['G2']),'M':2048,'metrics':metrics,'max_abs_closure':closure,
       'pass':max(v['bootstrap_upper95'] for v in metrics.values())<=.025 and closure<=1e-12}
    # G3.
    vals=[r['oracle_minus_equal'] for r in rows['G3']]
    result['groups']['G3']={'estimate':bootstrap(vals,13201),'test_vs_margin':ttest_one_sided(vals,.01),
       'pass':float(np.mean(vals))>=.01 and bootstrap(vals,13201)['ci95_percentile'][0]>0}
    # H2.
    h2vals=[r['difference_vs_fixed3'] for r in rows['H2']]; h2q=statistics.mean(r['adaptive_queries'] for r in rows['H2'])
    result['groups']['H2']={'estimate':bootstrap(h2vals,13301),'test_vs_margin':ttest_one_sided(h2vals,-.02),
       'mean_adaptive_queries':h2q,'fixed_queries':3,'pass':bootstrap(h2vals,13301)['ci95_percentile'][0]>-.02 and h2q<3}
    # H3/H4 on independent root set from the H3_H4 manifest group.
    rows['H3_H4']=[g3(s) for s in seeds['H3_H4']]
    (OUT/'H3_H4_raw.json').write_text(json.dumps({'group':'H3_H4','rows':rows['H3_H4']},indent=2)+'\n')
    h3=[r['dynamic_minus_equal'] for r in rows['H3_H4']]
    h3stat=bootstrap(h3,13401); h3test=ttest_one_sided(h3,0)
    result['groups']['H3']={'estimate':h3stat,'test_vs_zero':h3test,'pass':h3stat['mean']>=.01 and h3stat['ci95_percentile'][0]>0}
    result['groups']['H4']={'same_reward_estimand_as_H3':True,'estimate':h3stat,'test_vs_zero':h3test}
    # Independent paired timing benchmark; enforce 10ms by marking a timeout if any episode exceeds it.
    timing=[]
    for s in seeds['TIMING']:
        order=['dynamic','equal']; random.Random(s).shuffle(order); pair={}
        for method in order: pair[method]=timing_one(s,method)
        timing.append({'seed':s,'dynamic_ms':pair['dynamic'][0],'equal_ms':pair['equal'][0],
                       'dynamic_reward':pair['dynamic'][1],'equal_reward':pair['equal'][1]})
    def q(x,p): return float(np.quantile(np.asarray(x,float),p,method='higher'))
    dyn=[r['dynamic_ms'] for r in timing]; eq=[r['equal_ms'] for r in timing]
    result['groups']['H4']['timing']={'n':len(timing),'cap_ms':10.,
      'dynamic_p50_ms':q(dyn,.5),'dynamic_p95_ms':q(dyn,.95),'dynamic_p99_ms':q(dyn,.99),
      'equal_p50_ms':q(eq,.5),'equal_p95_ms':q(eq,.95),'equal_p99_ms':q(eq,.99),
      'dynamic_over_cap':sum(x>10 for x in dyn),'equal_over_cap':sum(x>10 for x in eq),
      'pass':q(dyn,.95)<=10 and q(eq,.95)<=10 and not any(x>10 for x in dyn+eq)}
    result['groups']['H4']['pass']=result['groups']['H3']['pass'] and result['groups']['H4']['timing']['pass']
    # Three-test family, Holm-adjusted one-sided tests. H4 shares H3's outcome statistic by design.
    pvals={'H2':result['groups']['H2']['test_vs_margin']['p_one_sided'],
           'H3':result['groups']['H3']['test_vs_zero']['p_one_sided'],
           'H4':result['groups']['H3']['test_vs_zero']['p_one_sided']}
    result['groups']['G5_holm_adjusted_p']=holm(pvals)
    result['groups']['G5_family_pass']=all(result['groups'][k]['pass'] and result['groups']['G5_holm_adjusted_p'][k]<=.05 for k in ['H2','H3','H4'])
    result['overall_corrected_replication_pass']=all([result['groups']['G1']['pass'],result['groups']['G2']['pass'],result['groups']['G3']['pass'],result['groups']['G5_family_pass']])
    result['raw_sha256']={p.name:sha(p) for p in OUT.glob('*_raw.json')}
    (OUT/'independent_replication_summary.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
