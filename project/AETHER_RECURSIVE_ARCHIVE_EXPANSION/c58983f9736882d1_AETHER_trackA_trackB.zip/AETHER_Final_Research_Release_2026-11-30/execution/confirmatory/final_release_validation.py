from __future__ import annotations
import json, hashlib, sys
from pathlib import Path
BASE=Path('/mnt/data/AETHER_TrackB_Redesign_v4_execution')
FROZEN=Path('/mnt/data/AETHER_TrackB_Redesign_v4_audited/AETHER_TrackB_Redesign_v4')

def fail(msg): raise SystemExit('FAIL: '+msg)

def collect_seed_values(o,out):
    if isinstance(o,dict):
        for k,v in o.items():
            if str(k).lower() in {'seed','seed_value','root_seed'}:
                try: out.add(int(v))
                except Exception: pass
            collect_seed_values(v,out)
    elif isinstance(o,list):
        for x in o: collect_seed_values(x,out)

summary=json.loads((BASE/'results/confirmatory_summary_v4.json').read_text())
analysis=json.loads((BASE/'results/confirmatory_analysis_v4.json').read_text())
audit=json.loads((BASE/'results/postrun_integrity_audit_v4.json').read_text())
if not audit.get('pass'): fail('post-run integrity audit not passed')
if not summary.get('overall_confirmatory',{}).get('all_confirmatory_primary_hypotheses_pass'): fail('primary confirmatory decision not all pass')
if not all(summary[g]['pass'] for g in ['G1','G2','G3']): fail('G1/G2/G3 gate decision')
if not all(summary['G5'][h]['pass'] for h in ['H2','H3','H4']): fail('H2/H3/H4 decision')
if summary['ledger']['consumed_count']!=356 or summary['ledger']['reserve_roots_used']!=0 or summary['ledger']['status_counts'].get('unused')!=39: fail('confirmatory ledger counts')
if not (analysis['G5']['H3']['same_registered_outcome_estimand_as_H4'] if 'same_registered_outcome_estimand_as_H4' in analysis['G5']['H3'] else summary['G5']['H4']['mean_difference']==summary['G5']['H3']['mean_difference']):
    fail('H3/H4 estimand synchronization')

# Seed family disjointness for v3 corrected paired ablation.
v3=json.loads((BASE/'results/exploratory_seed_manifest_v3.json').read_text())
v1=json.loads((BASE/'results/exploratory_seed_manifest_v1.json').read_text())
v2=json.loads((BASE/'results/exploratory_seed_manifest_v2.json').read_text())
dev=json.loads((FROZEN/'configs/development_seed_manifest_v4.json').read_text())
conf=json.loads((FROZEN/'configs/confirmatory_seed_manifest_v4.json').read_text())
def all_nested_seeds(x):
    s=set(); collect_seed_values(x,s)
    # manifests v1/v3 have bare seed arrays without seed-key dictionaries in some shapes
    def walk(o):
        if isinstance(o,dict):
            for v in o.values(): walk(v)
        elif isinstance(o,list):
            for v in o:
                if isinstance(v,int): s.add(v)
                else: walk(v)
    walk(x); return s
s1=all_nested_seeds(v1); s2=all_nested_seeds(v2); s3=all_nested_seeds(v3)
sdev={int(r['seed']) for group in dev['roots'].values() for r in group}
sconf={int(r['seed']) for group in conf['roots'].values() for r in group}
if len(s3)!=4000: fail(f'v3 seed count {len(s3)} != 4000')
if s3 & (s1|s2|sdev|sconf): fail('v3 seed overlap with exploratory v1/v2, development or confirmatory seeds')

# The signal weight is only a zero-vs-positive switch for this generated paired set.
sig=json.loads((BASE/'results/exploratory_paired_ablation_v3.json').read_text())['weights']
for w in ['0.25','0.75','1']:
    if abs(sig[w]['mean_return']-sig['0.5']['mean_return'])>1e-12: fail(f'positive weight {w} diverges from w=.5 mean')
    paired=sig[w]['paired_difference_vs_frozen_w_0_5']
    if any(abs(paired[k])>1e-12 for k in ['mean','ci95_lower','ci95_upper']): fail(f'positive weight {w} has nonzero paired difference')

# Required explanatory documents, manuscript files and figures.
required=[
 BASE/'reports/Exploratory_Robustness_Report_v1.md',
 BASE/'reports/Submission_Readiness_Checklist.md',
 BASE/'reports/AETHER_Final_Project_Synthesis_v1.md',
 BASE/'reports/AETHER_Final_Stages_Status_v1.md',
 BASE/'manuscript/TrackA_Manuscript_Draft_v3.md',
 BASE/'manuscript/TrackB_v4_Confirmatory_Manuscript_Draft_v1.md',
 BASE/'quarantine/exploratory_paired_ablation_v2_INVALIDATED.md',
]
required += sorted((BASE/'figures').glob('*.png'))
missing=[str(p) for p in required if not p.exists()]
if missing: fail('missing release files: '+', '.join(missing))

out={
 'classification':'final_release_validation',
 'pass':True,
 'confirmatory_primary_hypotheses_pass':True,
 'primary_roots_consumed':356,
 'reserve_roots_unused':39,
 'seed_family_v3_roots':len(s3),
 'seed_family_v3_overlap_with_v1_v2_dev_confirmatory':0,
 'corrected_positive_weight_plateau_checked':True,
 'invalidated_v2_note_present':True,
 'figures':len(list((BASE/'figures').glob('*.png'))),
 'required_release_files':len(required),
 'postrun_audit_pass':audit['pass'],
 'frozen_manifest_sha256':summary['freeze_integrity_manifest_sha256'],
 'execution_ledger_sha256':audit['execution_ledger_sha256'],
 'confirmatory_raw_result_hashes':audit['raw_result_hashes'],
}
p=BASE/'results/final_release_validation_v1.json'
p.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out,indent=2))
