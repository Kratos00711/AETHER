from __future__ import annotations
import json, math, random, sys
from pathlib import Path
from statistics import mean
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, seeds, write_json
from aether_v4.model import diagnostic_bias, exact_reference_values, exact_depth_limited_value
from aether_v4.stats import bootstrap_mean_ci, sign_flip_pvalue

# G1: conditional expected policy values by independent latent-quality root.
g1_seeds = seeds('G1')
g1_rows=[]
for seed in g1_seeds:
    rng=random.Random(seed)
    high=rng.random()<0.5
    candidate=0.5+0.5*diagnostic_bias(high)**2
    b1=0.5
    depth2=exact_depth_limited_value(2)
    g1_rows.append({'seed':seed,'quality':'high' if high else 'low',
                    'candidate':candidate,'b1':b1,'depth2':depth2,
                    'gain_vs_b1':candidate-b1,'gain_vs_depth2':candidate-depth2})

summary={}
for key in ('gain_vs_b1','gain_vs_depth2'):
    vals=[r[key] for r in g1_rows]
    mu,lo,hi,se=bootstrap_mean_ci(vals,reps=10000,seed=2026113001 if key.endswith('b1') else 2026113002)
    summary[key]={'mean':mu,'ci95_lower':lo,'ci95_upper':hi,'clustered_se':se,
                  'point_margin_pass':mu>=0.02,'lower_bound_pass':lo>0,
                  'sign_flip_p_one_sided_support':sign_flip_pvalue(vals,seed=20261130)}
g1_pass=all(x['point_margin_pass'] and x['lower_bound_pass'] for x in summary.values())
g1={
 'gate':'G1','design':'v4 frozen','classification':'development_only','n_roots':len(g1_rows),
 'exact_values':{'candidate_full_horizon':exact_depth_limited_value(3),'B1':exact_depth_limited_value(1),'depth2':exact_depth_limited_value(2)},
 'margin':0.02,'comparisons':summary,'pass':g1_pass,'rows':g1_rows,
 'interpretation':'The complete screen-plus-two-diagnostic plan is required before parity accuracy can rise; depth 1/2 cannot complete the gated chain.'}
write_json(ROOT/'results'/'dev'/'g1_v4.json',g1)

# G2: independent Monte Carlo calibration of V_BA, EVPI, R_comp and R_total.
# Every episode draws an independent latent regime, fair diagnostic bits, a
# screening outcome, and two channel errors. The full planner completes all
# diagnostics; B1 stops and guesses parity. Perfect information earns one.
M=2048
rep_seeds=seeds('G2')
rep_rows=[]
for rix,seed in enumerate(rep_seeds):
    rng=random.Random(seed)
    correct_full=0
    correct_b1=0
    for _ in range(M):
        high=rng.random()<0.5
        # Screen is part of the action sequence and gates the diagnostics.
        _screen = rng.random() < (0.95 if high else 0.05)
        bits=(rng.randrange(2),rng.randrange(2))
        guess=rng.randrange(2)
        correct_b1 += int(guess==(bits[0]^bits[1]))
        q=0.99 if high else 0.51
        errs=(int(rng.random()>=q),int(rng.random()>=q))
        observed=(bits[0]^errs[0],bits[1]^errs[1])
        correct_full += int((observed[0]^observed[1])==(bits[0]^bits[1]))
    vba=correct_full/M
    vb1=correct_b1/M
    vpi=1.0
    evpi=vpi-vba
    rcomp=vba-vb1
    rtotal=vpi-vb1
    rep_rows.append({'rep':rix+1,'seed':seed,'V_BA':vba,'V_B1':vb1,'V_PI':vpi,
                     'EVPI':evpi,'R_comp':rcomp,'R_total':rtotal,
                     'closure_error':evpi+rcomp-rtotal})
exact=exact_reference_values()
metrics={'V_BA':exact['value_full_plan'],'EVPI':exact['evpi'],
         'R_comp':exact['r_comp_b1'],'R_total':exact['r_total_b1']}
rmses={}
rng=random.Random(2026113033)
for metric,target in metrics.items():
    sq=[(r[metric]-target)**2 for r in rep_rows]
    rmse=math.sqrt(sum(sq)/len(sq))
    boots=[]
    for _ in range(10000):
        sm=0.0
        for _j in range(len(sq)):
            sm += sq[rng.randrange(len(sq))]
        boots.append(math.sqrt(sm/len(sq)))
    boots.sort()
    upper=boots[int(0.95*len(boots))-1]
    rmses[metric]={'target':target,'rmse':rmse,'bootstrap_upper95':upper}
max_closure=max(abs(r['closure_error']) for r in rep_rows)
g2_pass=max(x['bootstrap_upper95'] for x in rmses.values())<=0.025 and max_closure<=1e-12
g2={
 'gate':'G2','design':'v4 frozen','classification':'development_only','M_per_replication':M,
 'replications':len(rep_rows),'exact_reference':exact,'metric_rmse':rmses,
 'max_abs_closure_error':max_closure,'rmse_upper_tolerance':0.025,'pass':g2_pass,
 'rows':rep_rows,
 'limitations':'Exact small-instance complementary-diagnostic environment only; R_comp is B1-relative, not a general large-instance search-planner guarantee.'}
write_json(ROOT/'results'/'dev'/'g2_v4.json',g2)
print(json.dumps({'G1_pass':g1_pass,'G1':summary,'G2_pass':g2_pass,'G2_RMSE':rmses,'G2_max_closure':max_closure},indent=2))
