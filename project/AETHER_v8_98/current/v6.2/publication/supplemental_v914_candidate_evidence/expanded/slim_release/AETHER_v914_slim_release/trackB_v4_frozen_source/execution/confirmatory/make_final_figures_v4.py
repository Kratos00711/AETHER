from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

BASE=Path('/mnt/data/AETHER_TrackB_Redesign_v4_execution')
RES=BASE/'results'; FIG=BASE/'figures'; FIG.mkdir(exist_ok=True)
conf=json.loads((RES/'confirmatory_analysis_v4.json').read_text())
summary=json.loads((RES/'confirmatory_summary_v4.json').read_text())
sens=json.loads((RES/'exploratory_robustness_v1.json').read_text())['allocator_screen_sensitivity']
paired=json.loads((RES/'exploratory_paired_ablation_v3.json').read_text())

# Figure 1: G1 contrast and margin
fig,ax=plt.subplots(figsize=(7.2,4.4))
g=conf['G1']['comparisons']['gain_vs_b1']['bootstrap']
labels=['Full-horizon planner vs B1','Full-horizon planner vs depth-2']
means=[g['mean'],conf['G1']['comparisons']['gain_vs_depth2']['bootstrap']['mean']]
lo=[g['ci95_lower'],conf['G1']['comparisons']['gain_vs_depth2']['bootstrap']['ci95_lower']]
hi=[g['ci95_upper'],conf['G1']['comparisons']['gain_vs_depth2']['bootstrap']['ci95_upper']]
y=np.arange(2)
ax.errorbar(means,y,xerr=[np.array(means)-lo,np.array(hi)-means],fmt='o',capsize=4)
ax.axvline(.02,linestyle='--',label='Registered margin (+0.02)')
ax.axvline(0,linewidth=.8)
ax.set_yticks(y,labels); ax.invert_yaxis(); ax.set_xlabel('Paired normalized reward improvement')
ax.set_title('G1 confirmatory result (64 independent roots)'); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(FIG/'fig1_g1_multistep_effect.png',dpi=220); plt.close(fig)

# Figure 2: G2 calibration
metrics=conf['G2']['metrics']; names=['V_BA','EVPI','R_comp','R_total']
means=[metrics[n]['rmse'] for n in names]; ups=[metrics[n]['bootstrap_upper95'] for n in names]
fig,ax=plt.subplots(figsize=(7.2,4.4)); x=np.arange(len(names)); w=.36
ax.bar(x-w/2,means,width=w,label='Observed RMSE')
ax.bar(x+w/2,ups,width=w,label='Upper 95% RMSE bound')
ax.axhline(.025,linestyle='--',label='Registered tolerance (0.025)')
ax.set_xticks(x,names); ax.set_ylabel('RMSE'); ax.set_title('G2 calibration across exact targets'); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(FIG/'fig2_g2_calibration.png',dpi=220); plt.close(fig)

# Figure 3: primary G5 effect estimates
items=[('H2: adaptive stopping',conf['G5']['H2']['bootstrap']),('H3: dynamic allocation',conf['G5']['H3']['bootstrap']),('H4: allocation under cap',conf['G5']['H4']['bootstrap'])]
fig,ax=plt.subplots(figsize=(7.4,4.6)); y=np.arange(len(items))
means=[v['mean'] for _,v in items]; lo=[v['ci95_lower'] for _,v in items]; hi=[v['ci95_upper'] for _,v in items]
ax.errorbar(means,y,xerr=[np.array(means)-lo,np.array(hi)-means],fmt='o',capsize=4)
ax.axvline(0,linewidth=.8); ax.axvline(.01,linestyle='--',label='H3/H4 registered margin (+0.01)'); ax.axvline(-.02,linestyle=':',label='H2 non-inferiority margin (−0.02)')
ax.set_yticks(y,[i[0] for i in items]); ax.invert_yaxis(); ax.set_xlabel('Paired normalized net-utility / return difference')
ax.set_title('G5 confirmatory effect estimates (95% paired bootstrap intervals)'); ax.legend(frameon=False,loc='lower right')
fig.tight_layout(); fig.savefig(FIG/'fig3_g5_primary_effects.png',dpi=220); plt.close(fig)

# Figure 4: p95 measured runtime
r=summary['G5']['H4']; methods=['Dynamic allocator','Equal split']; vals=[r['dynamic_runtime']['p95_ms'],r['equal_split_runtime']['p95_ms']]
fig,ax=plt.subplots(figsize=(6.8,4.2)); ax.bar(methods,vals)
ax.axhline(r['wallclock_cap_ms_p95'],linestyle='--',label='Registered p95 cap (10 ms)')
ax.set_ylabel('p95 end-to-end latency (ms)'); ax.set_title('H4 runtime feasibility (5,000 episodes per method)'); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(FIG/'fig4_h4_runtime.png',dpi=220); plt.close(fig)

# Figure 5: sensitivity sweep, paired dynamic advantage vs three baselines
xs=np.array([float(k) for k in sens])
series=[('Round-robin equal', 'dynamic_minus_round_robin_equal'),('Fixed prior', 'dynamic_minus_fixed_prior'),('Rotating pair-balanced', 'dynamic_minus_pair_aware_balanced')]
fig,ax=plt.subplots(figsize=(7.4,4.7))
for label,key in series:
    m=np.array([sens[f'{x:.2f}'][key]['mean'] for x in xs])
    lo=np.array([sens[f'{x:.2f}'][key]['ci95_lower'] for x in xs])
    hi=np.array([sens[f'{x:.2f}'][key]['ci95_upper'] for x in xs])
    ax.errorbar(xs,m,yerr=[m-lo,hi-m],marker='o',capsize=3,label=label)
ax.axhline(0,linewidth=.8); ax.set_xlabel('True screen sensitivity (policy assumes 0.95)')
ax.set_ylabel('Dynamic allocator paired return advantage'); ax.set_title('Exploratory screen-misspecification sensitivity (n=2,000 per level)')
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(FIG/'fig5_allocator_sensitivity.png',dpi=220); plt.close(fig)

# Figure 6: H2 compute cost sensitivity
costs=paired['cost_sensitivity']; xs=np.array([float(k) for k in costs]); means=np.array([costs[k]['adaptive_minus_best_fixed']['mean'] for k in costs]); lo=np.array([costs[k]['adaptive_minus_best_fixed']['ci95_lower'] for k in costs]); hi=np.array([costs[k]['adaptive_minus_best_fixed']['ci95_upper'] for k in costs])
fig,ax=plt.subplots(figsize=(7.0,4.4)); ax.errorbar(xs,means,yerr=[means-lo,hi-means],marker='o',capsize=4)
ax.axhline(0,linewidth=.8); ax.set_xlabel('Cost per query unit'); ax.set_ylabel('Adaptive minus best fixed net utility')
ax.set_title('Exploratory H2 query-cost sensitivity (paired n=2,000)')
fig.tight_layout(); fig.savefig(FIG/'fig6_stopping_cost_sensitivity.png',dpi=220); plt.close(fig)

# Figure 7: paired signal-weight ablation
weights=paired['weights']; ws=np.array([float(k) for k in weights]); vals=np.array([weights[k]['mean_return'] for k in weights]); lows=np.array([weights[k]['ci95_mean']['ci95_lower'] for k in weights]); highs=np.array([weights[k]['ci95_mean']['ci95_upper'] for k in weights])
fig,ax=plt.subplots(figsize=(7.0,4.4)); ax.errorbar(ws,vals,yerr=[vals-lows,highs-vals],marker='o',capsize=4)
ax.set_xlabel('Frozen score blend weight w'); ax.set_ylabel('Mean normalized terminal return')
ax.set_title('Exploratory paired signal-weight ablation (n=2,000 common roots)')
fig.tight_layout(); fig.savefig(FIG/'fig7_signal_weight_ablation.png',dpi=220); plt.close(fig)

print('Wrote',len(list(FIG.glob('*.png'))),'figures to',FIG)
