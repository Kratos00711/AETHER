from __future__ import annotations
import json, math, random, statistics, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, seeds, write_json
from aether_v4.allocator import make_root, evaluate_allocation, dynamic_completed, equal_split_completed, normalized_return, diagnostic_counts, diagnostic_step_work
from aether_v4.model import diagnostic_bias, adaptive_stopping_policy, COMPUTE_COST, exact_reference_values
from aether_v4.stats import bootstrap_mean_ci, required_n_superiority, required_n_noninferiority

# G3: latent-quality oracle headroom versus equal-share allocation.
g3_rows=[]
for seed in seeds('G3'):
    root=make_root(seed)
    out=evaluate_allocation(root,10)
    g3_rows.append({'seed':seed,'dynamic_return':out['dynamic_return'],
                    'equal_split_return':out['equal_split_return'],
                    'oracle_return':out['oracle_return'],
                    'fixed_prior_return':out['fixed_prior_return'],
                    'oracle_gain':out['oracle_return']-out['equal_split_return']})
vals=[r['oracle_gain'] for r in g3_rows]
mu,lo,hi,se=bootstrap_mean_ci(vals,reps=10000,seed=2026113041)
g3={
 'gate':'G3','design':'v4 frozen','classification':'development_only','n_roots':len(g3_rows),
 'margin':0.01,'oracle_minus_equal':{'mean':mu,'ci95_lower':lo,'ci95_upper':hi,'clustered_se':se,
                                    'point_margin_pass':mu>=0.01,'lower_bound_pass':lo>0},
 'pass':mu>=0.01 and lo>0,'rows':g3_rows,
 'scope':'Privileged latent-quality upper-bound headroom only; does not establish a learned allocator.'}
write_json(ROOT/'results'/'dev'/'g3_v4.json',g3)

# G5-H2: adaptive stopping versus the best fixed query budget under a compute price.
# Exact prior analysis selects fixed budget 3 over fixed budgets 0,1,2.
h2_rows=[]
for seed in seeds('G5_H2'):
    rng=random.Random(seed)
    high=rng.random()<0.5
    screen_positive=rng.random() < (0.95 if high else 0.05)
    bias=diagnostic_bias(high)
    full_accuracy=0.5+0.5*bias*bias
    fixed_queries=3
    fixed_net=full_accuracy-fixed_queries*COMPUTE_COST
    adaptive_compute=adaptive_stopping_policy(screen_positive)
    adaptive_queries=1+(2 if adaptive_compute else 0)
    adaptive_accuracy=full_accuracy if adaptive_compute else 0.5
    adaptive_net=adaptive_accuracy-adaptive_queries*COMPUTE_COST
    h2_rows.append({'seed':seed,'quality':'high' if high else 'low','screen_positive':screen_positive,
                    'adaptive_net':adaptive_net,'fixed_budget_3_net':fixed_net,
                    'difference':adaptive_net-fixed_net,
                    'adaptive_queries':adaptive_queries,'fixed_queries':fixed_queries})
h2_diff=[r['difference'] for r in h2_rows]
h2_mu,h2_lo,h2_hi,h2_se=bootstrap_mean_ci(h2_diff,reps=10000,seed=2026113051)
h2_compute=statistics.mean(r['adaptive_queries'] for r in h2_rows)
exact_model=exact_reference_values()
fixed_budget_reference={
 'budget_0_queries':0.5,
 'budget_1_query':0.5-COMPUTE_COST,
 'budget_2_queries':0.5-2*COMPUTE_COST,
 'budget_3_queries':exact_model['value_full_plan']-3*COMPUTE_COST,
}
h2={
 'comparison':'adaptive stopping minus best fixed budget','n_roots':len(h2_rows),
 'noninferiority_margin':0.02,'mean_net_utility_difference':h2_mu,'ci95_lower':h2_lo,'ci95_upper':h2_hi,
 'clustered_se':h2_se,'expected_adaptive_queries':h2_compute,'fixed_queries':3.0,
 'fixed_budget_reference_net_utilities':fixed_budget_reference,
 'best_fixed_budget_queries':max(fixed_budget_reference,key=fixed_budget_reference.get),
 'adaptive_exact_expected_net_utility':exact_model['adaptive_stopping_net_utility'],
 'best_fixed_exact_expected_net_utility':exact_model['fixed_budget_net_utility'],
 'exact_expected_net_advantage':exact_model['adaptive_stopping_net_advantage'],
 'fewer_compute_pass':h2_compute<3.0,'noninferiority_pass':h2_lo>-0.02,
 'pass':h2_lo>-0.02 and h2_compute<3.0,'rows':h2_rows}

# G5-H3/H4: dynamic versus equal split at equal query units, then common wall-clock cap.
h34_seeds=seeds('G5_H3_H4')
h34_rows=[]
for seed in h34_seeds:
    root=make_root(seed)
    out=evaluate_allocation(root,10)
    h34_rows.append({'seed':seed,'dynamic_return':out['dynamic_return'],
                     'equal_split_return':out['equal_split_return'],
                     'difference':out['dynamic_return']-out['equal_split_return']})
h34_diff=[r['difference'] for r in h34_rows]
h34_mu,h34_lo,h34_hi,h34_se=bootstrap_mean_ci(h34_diff,reps=10000,seed=2026113052)

# Runtime microbenchmark: each operation includes root generation, controller,
# environment outcome evaluation, and return calculation. Warm-up is excluded.
def timed_method(method, n=5000):
    durations=[]
    scores=0.0
    for i in range(n):
        seed=900000000+i
        t0=time.perf_counter_ns()
        root=make_root(seed)
        if method=='dynamic':
            chosen=dynamic_completed(root.public_view(),10)
        else:
            chosen=equal_split_completed(4,10)
        counts=diagnostic_counts(root,chosen,10)
        _transition_checksum, realized_return=diagnostic_step_work(root,counts,seed ^ 0x5A5A5A5A)
        scores += realized_return
        durations.append((time.perf_counter_ns()-t0)/1_000_000.0)
    durations.sort()
    p50=durations[int(0.50*(n-1))]
    p95=durations[int(0.95*(n-1))]
    p99=durations[int(0.99*(n-1))]
    return {'n':n,'p50_ms':p50,'p95_ms':p95,'p99_ms':p99,'mean_ms':statistics.mean(durations),'mean_realized_terminal_return':scores/n}

def timed_h2(method, n=5000):
    durations=[]
    score=0.0
    for i in range(n):
        seed=910000000+i
        t0=time.perf_counter_ns()
        rng=random.Random(seed)
        high=rng.random()<0.5
        positive=rng.random() < (0.95 if high else 0.05)
        bias=diagnostic_bias(high)
        full_accuracy=0.5+0.5*bias*bias
        if method=='adaptive':
            use=adaptive_stopping_policy(positive)
            queries=1+(2 if use else 0)
            acc=full_accuracy if use else 0.5
        else:
            use=True
            queries=3
            acc=full_accuracy
        if use:
            q=0.99 if high else 0.51
            for _j in range(2):
                latent=rng.randrange(2)
                _observed=latent ^ int(rng.random() >= q)
        score += acc-queries*COMPUTE_COST
        durations.append((time.perf_counter_ns()-t0)/1_000_000.0)
    durations.sort()
    return {'n':n,'p50_ms':durations[int(.50*(n-1))],
            'p95_ms':durations[int(.95*(n-1))],
            'p99_ms':durations[int(.99*(n-1))],
            'mean_ms':statistics.mean(durations),'mean_net_utility':score/n}

dyn_time=timed_method('dynamic')
eq_time=timed_method('equal')
adaptive_time=timed_h2('adaptive')
fixed_time=timed_h2('fixed')
wallclock_cap_ms=10.0
same_query_units=10
h3_pass=h34_mu>=0.01 and h34_lo>0
h4_pass=h34_mu>=0.01 and h34_lo>0 and dyn_time['p95_ms']<=wallclock_cap_ms and eq_time['p95_ms']<=wallclock_cap_ms
h34={
 'comparison':'dynamic minus equal split','n_roots':len(h34_rows),'same_query_units_per_project_suite':same_query_units,
 'mean_return_difference':h34_mu,'ci95_lower':h34_lo,'ci95_upper':h34_hi,'clustered_se':h34_se,
 'superiority_margin':0.01,'query_budget_equal':True,'H3_pass':h3_pass,
 'common_wallclock_cap_ms':wallclock_cap_ms,'dynamic_runtime':dyn_time,'equal_split_runtime':eq_time,
 'H4_pass':h4_pass,'rows':h34_rows}

# Multiplicity-aware planning under one-sided Bonferroni alpha=.05/3.
alpha=0.05/3
h2_sd=statistics.stdev(h2_diff)
h34_sd=statistics.stdev(h34_diff)
n_h2=required_n_noninferiority(h2_mu,h2_sd,0.02,alpha=alpha)
n_h3=required_n_superiority(h34_mu,h34_sd,0.01,alpha=alpha)
n_h4=required_n_superiority(h34_mu,h34_sd,0.01,alpha=alpha)
# Include G1 necessity in the total study workload, even though the G5 primary
# multiplicity family is H2/H3/H4.
g1_saved=json.loads((ROOT/'results'/'dev'/'g1_v4.json').read_text())
g1_diff=[r['gain_vs_depth2'] for r in g1_saved['rows']]
g1_mean=statistics.mean(g1_diff)
g1_sd=statistics.stdev(g1_diff)
n_g1=required_n_superiority(g1_mean,g1_sd,0.02,alpha=alpha)
# Floor the confirmatory per-condition N at 64 to avoid tiny normal-approximation
# sample sizes, then add the preregistered 10% reserve block.
confirm_n={'G1':max(64, n_g1), 'G2_replications':100,
           'G3':64, 'H2':max(64,n_h2), 'H3_H4':max(64,max(n_h3,n_h4))}
reserve=lambda n: math.ceil(n*1.10)
reserve_n={k:reserve(v) for k,v in confirm_n.items()}
# Runtime includes the measured controller + environment stepping. A fixed
# 60-second end-to-end planning allowance is reserved for cold start, file I/O,
# analysis, and machine variability; the hard operational cap is 600 seconds.
projected_core_sec = (
 reserve_n['H2']*(adaptive_time['p95_ms']+fixed_time['p95_ms'])/1000.0 +
 reserve_n['H3_H4']*(dyn_time['p95_ms']+eq_time['p95_ms'])/1000.0 +
 reserve_n['G1']*2*0.0001 + reserve_n['G3']*4*0.0001 +
 reserve_n['G2_replications']*2048*0.000002
)
projected_total_sec=max(60.0,projected_core_sec*10.0)
compute_budget_sec=600.0

def normal_cdf(x):
    return 0.5*(1.0+math.erf(x/math.sqrt(2.0)))
def achieved_power(mean_effect, sd, n, margin, direction):
    se=sd/math.sqrt(n)
    dist=(mean_effect-margin) if direction=='superiority' else (mean_effect+margin)
    return normal_cdf(dist/se-2.128)
power={
 'one_sided_alpha_per_comparison':alpha,'target_power':0.80,
 'G1_observed_effect':g1_mean,'G1_paired_sd':g1_sd,'G1_required_n_80pct':n_g1,
 'G1_power_at_frozen_n':achieved_power(g1_mean,g1_sd,confirm_n['G1'],0.02,'superiority'),
 'H2_observed_effect':h2_mu,'H2_paired_sd':h2_sd,
 'H2_required_n_80pct':n_h2,'H2_power_at_frozen_n':achieved_power(h2_mu,h2_sd,confirm_n['H2'],0.02,'noninferiority'),
 'H3_observed_effect':h34_mu,'H3_paired_sd':h34_sd,
 'H3_required_n_80pct':n_h3,'H3_power_at_frozen_n':achieved_power(h34_mu,h34_sd,confirm_n['H3_H4'],0.01,'superiority'),
 'H4_required_n_80pct':n_h4,'H4_power_at_frozen_n':achieved_power(h34_mu,h34_sd,confirm_n['H3_H4'],0.01,'superiority'),
 'H2_runtime':{'adaptive':adaptive_time,'fixed':fixed_time},
 'reserve_fraction':0.10,'confirmatory_sample_sizes_before_reserve':confirm_n,
 'confirmatory_sample_sizes_with_reserve':reserve_n,
 'projected_confirmatory_workload_seconds_core':projected_core_sec,
 'projected_total_confirmatory_workload_seconds_conservative':projected_total_sec,
 'declared_compute_budget_seconds':compute_budget_sec,
 'within_compute_budget':projected_total_sec<=compute_budget_sec,
 'power_feasibility_pass':min(power for key,power in {
     'G1':achieved_power(g1_mean,g1_sd,confirm_n['G1'],0.02,'superiority'),
     'H2':achieved_power(h2_mu,h2_sd,confirm_n['H2'],0.02,'noninferiority'),
     'H3':achieved_power(h34_mu,h34_sd,confirm_n['H3_H4'],0.01,'superiority'),
     'H4':achieved_power(h34_mu,h34_sd,confirm_n['H3_H4'],0.01,'superiority')}.items())>=0.80,
}

g5_pass=(h2['pass'] and h3_pass and h4_pass and power['power_feasibility_pass'] and power['within_compute_budget'])
g5={
 'gate':'G5','design':'v4 frozen','classification':'development_only',
 'primary_comparisons':{'H2':h2,'H3_H4':h34},'power_runtime':power,'pass':g5_pass,
 'interpretation':'Development feasibility for the v4 synthetic diagnostic benchmark only. H4 is a common-cap check using measured end-to-end p95 per episode; both methods complete the same 10-query suite under the cap.'}
write_json(ROOT/'results'/'dev'/'g5_v4.json',g5)
print(json.dumps({'G3_pass':g3['pass'],'G3_effect':g3['oracle_minus_equal'],
                  'G5_H2':{k:v for k,v in h2.items() if k!='rows'},
                  'G5_H3_H4':{k:v for k,v in h34.items() if k!='rows'},
                  'G5_power':power,'G5_pass':g5_pass},indent=2))
