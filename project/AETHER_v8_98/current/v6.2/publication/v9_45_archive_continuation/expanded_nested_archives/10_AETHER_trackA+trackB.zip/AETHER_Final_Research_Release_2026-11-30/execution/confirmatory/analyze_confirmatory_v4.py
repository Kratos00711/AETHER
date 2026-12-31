from __future__ import annotations
import hashlib,json,math,statistics,sys
from pathlib import Path
import numpy as np
from scipy.stats import t as student_t
ROOT=Path('/mnt/data/AETHER_TrackB_Redesign_v4_audited/AETHER_TrackB_Redesign_v4')
OUT=Path('/mnt/data/AETHER_TrackB_Redesign_v4_execution')
BOOT=10000

def load_group(name): return json.loads((OUT/'results'/f'{name}_checkpoint.json').read_text())['rows']
def boot(v,seed):
    a=np.asarray(v,float); n=len(a); rng=np.random.default_rng(seed)
    # Stream in manageable batches to limit memory.
    means=[]
    for start in range(0,BOOT,500):
        reps=min(500,BOOT-start); idx=rng.integers(0,n,size=(reps,n),endpoint=False)
        means.extend(np.mean(a[idx],axis=1).tolist())
    return {'mean':float(a.mean()),'ci95_lower':float(np.quantile(means,.025)),
            'ci95_upper':float(np.quantile(means,.975)),'paired_sd':float(a.std(ddof=1)),
            'bootstrap_reps':BOOT}
def one_sided_t(v,null):
    a=np.asarray(v,float)-null; n=len(a); sd=float(a.std(ddof=1)); se=sd/math.sqrt(n)
    stat=float(a.mean()/se); p=float(student_t.sf(stat,n-1))
    return {'t_statistic':stat,'df':n-1,'p_one_sided':p,'null_value':null}
def holm(p):
    pairs=sorted(p.items(),key=lambda kv:kv[1]); out={}; running=0.0; m=len(pairs)
    for i,(k,v) in enumerate(pairs):
        running=max(running,min(1.0,(m-i)*v)); out[k]=running
    return out

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    g1=load_group('G1'); g2=load_group('G2'); g3=load_group('G3'); h2=load_group('G5_H2'); h34=load_group('G5_H3_H4')
    g1_comps={}
    for j,key in enumerate(('gain_vs_b1','gain_vs_depth2')):
        vals=[r[key] for r in g1]
        g1_comps[key]={'bootstrap':boot(vals,6100+j),'test_vs_margin':one_sided_t(vals,.02)}
    g3v=[r['oracle_gain'] for r in g3]
    g3_stat={'bootstrap':boot(g3v,6200),'test_vs_margin':one_sided_t(g3v,.01)}
    h2v=[r['difference'] for r in h2]; h34v=[r['difference'] for r in h34]
    h2_boot=boot(h2v,6300); h3_boot=boot(h34v,6301)
    h2test=one_sided_t(h2v,-.02); h3test=one_sided_t(h34v,0.0)
    raw={'H2':h2test['p_one_sided'],'H3':h3test['p_one_sided'],'H4':h3test['p_one_sided']}
    adj=holm(raw)
    q=statistics.mean(r['adaptive_queries'] for r in h2)
    result={'classification':'independent_postrun_statistical_analysis','method':'paired root-level percentile bootstrap (10k) and one-sided paired t tests; Holm step-down on H2/H3/H4',
      'G1':{'n':len(g1),'comparisons':g1_comps,'pass':all(g1_comps[k]['bootstrap']['mean']>=.02 and g1_comps[k]['bootstrap']['ci95_lower']>0 for k in g1_comps)},
      'G2':json.loads((OUT/'results'/'confirmatory_summary_v4.json').read_text())['G2'],
      'G3':{'n':len(g3),'oracle_minus_equal':g3_stat,'pass':g3_stat['bootstrap']['mean']>=.01 and g3_stat['bootstrap']['ci95_lower']>0},
      'G5':{'n_H2':len(h2),'n_H3_H4':len(h34),'H2':{'bootstrap':h2_boot,'test':h2test,'holm_adjusted_p':adj['H2'],'mean_adaptive_queries':q,'fixed_queries':3,'pass':h2_boot['ci95_lower']>-.02 and q<3 and adj['H2']<.05},
            'H3':{'bootstrap':h3_boot,'test':h3test,'holm_adjusted_p':adj['H3'],'pass':h3_boot['mean']>=.01 and h3_boot['ci95_lower']>0 and adj['H3']<.05},
            'H4':{'same_registered_outcome_estimand_as_H3':True,'bootstrap':h3_boot,'test':h3test,'holm_adjusted_p':adj['H4'],'pass':h3_boot['mean']>=.01 and h3_boot['ci95_lower']>0 and adj['H4']<.05},
            'holm_adjusted_p_values':adj},
      'raw_data_sha256':{n:sha(OUT/'results'/f'{n}_checkpoint.json') for n in ['G1','G2','G3','G5_H2','G5_H3_H4']},
      'freeze_manifest_sha256':sha(ROOT/'prereg'/'freeze_integrity_v4.json'),
      'analysis_script_sha256':sha(Path(__file__))}
    (OUT/'results'/'confirmatory_analysis_v4.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
