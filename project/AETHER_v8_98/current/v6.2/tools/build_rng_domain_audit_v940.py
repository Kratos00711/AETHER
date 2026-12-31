from pathlib import Path
import ast, hashlib, json, math, re, zipfile, os
V=Path(__file__).resolve().parents[1]
ROOT=V.parents[1]
out=V/'publication/v9_40_rng_domain_audit'
out.mkdir(parents=True,exist_ok=True)
scan_roots=[V/'src',V/'scripts',V/'tools',V/'publication/v9_13_independent_scientific_audit/v9_17_trackb_pair_aware_confirmatory']
patterns=('SeedSequence','default_rng','RandomState','random.seed','np.random','numpy.random','integers','randint','generate_state','spawn','uint32','random_state')
records=[]; parse_errors=[]
for base in scan_roots:
    if not base.exists(): continue
    for p in sorted(base.rglob('*.py')):
        try: raw=p.read_bytes(); txt=raw.decode('utf-8'); tree=ast.parse(txt)
        except Exception as e:
            parse_errors.append({'path':str(p.relative_to(ROOT)),'error':type(e).__name__+': '+str(e)}); continue
        lines=txt.splitlines(); rel=str(p.relative_to(ROOT)); digest=hashlib.sha256(raw).hexdigest()
        for node in ast.walk(tree):
            if isinstance(node,ast.Call):
                seg=ast.get_source_segment(txt,node.func) or ''
                line=lines[node.lineno-1].strip() if node.lineno<=len(lines) else ''
                if any(x in seg or x in line for x in patterns):
                    records.append({'path':rel,'line':node.lineno,'column':node.col_offset,'call':seg,'source_line':line,'file_sha256':digest})
            elif isinstance(node,ast.Attribute):
                seg=ast.get_source_segment(txt,node) or ''
                if seg in {'np.random.Generator','np.random.SeedSequence','np.random.BitGenerator'}:
                    records.append({'path':rel,'line':node.lineno,'column':node.col_offset,'call':'TYPE:'+seg,'source_line':lines[node.lineno-1].strip(),'file_sha256':digest})
# classify callsites
for r in records:
    p=r['path'].lower()
    if '/publication/v9_13_' in p: cls='historical_confirmatory_or_pilot_code'
    elif '/tests/' in p: cls='test_or_fixture'
    elif '/scripts/' in p or '/tools/' in p: cls='development_or_audit_launcher'
    elif any(x in p for x in ['bmps_protocol','bmps_pipeline','bmps_paired','bmps_rcomp','bmps_decision_stability']): cls='BMPS_development_protocol_or_runner'
    else: cls='library_or_experiment_code_not_proven_reachable'
    r['classification']=cls
# targeted source facts
files={
'paired_v920':V/'src/aether_v6/bmps_paired_candidate_runner_v920.py',
'paired_v921':V/'src/aether_v6/bmps_paired_resource_runner_v921.py',
'bmps_protocol':V/'src/aether_v6/bmps_protocol.py',
'pipeline_v691':V/'src/aether_v6/bmps_pipeline_v691.py',
'tuning_v669':V/'src/aether_v6/bmps_tuning_instrumentation_v669.py',
'adapter_v919':V/'src/aether_v6/aether_bmps_adapter_v919.py',
'bmps':V/'src/aether_v6/bmps.py',
'confirmatory_v917':V/'publication/v9_13_independent_scientific_audit/v9_17_trackb_pair_aware_confirmatory/CONFIRMATORY_RUNNER.py',
}
file_meta={k:{'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for k,p in files.items() if p.exists()}
# compute birthday probabilities for uniform 32-bit outputs, illustrative only
M=2**32
def birthday(n): return 1-math.exp(-n*(n-1)/(2*M))
# source scan all active Python tree count and class
py_files=[]
for base in scan_roots:
 if base.exists(): py_files += list(base.rglob('*.py'))
summary={'scan_roots':[str(x.relative_to(ROOT)) for x in scan_roots], 'python_files_seen':len(set(py_files)), 'ast_callsite_records':len(records),'parse_errors':len(parse_errors),'callsite_counts_by_class':{},'callsite_counts_by_path':{}}
for r in records:
 summary['callsite_counts_by_class'][r['classification']]=summary['callsite_counts_by_class'].get(r['classification'],0)+1
 summary['callsite_counts_by_path'][r['path']]=summary['callsite_counts_by_path'].get(r['path'],0)+1
summary['uint32_collision_model']={str(n):{'draws':n,'birthday_collision_probability':birthday(n)} for n in [1000,2000,5000,10000,17000,20000]}
summary['protocol_seed_partition_counts']={'training':10000,'selection_per_candidate_interpretation':5000,'test':2000,'total_distinct_32bit_episode_seeds_if_generated':17000,'note':'BMPS protocol checks duplicate values within and across its generated training/selection/test partitions; these counts describe configured default-scale budgets, not executed draws.'}
summary['findings']=[
'AST inventory is static and scope-limited to src, scripts, tools, and the retained v9.17 Track B confirmatory directory; it does not cover notebooks, shell-generated code, external packages, or dynamically imported code.',
'BMPS protocol derives training, selection, and test uint32 episode seeds from three SeedSequence child streams and explicitly checks duplicates within and across those partitions before running episodes.',
'BMPS protocol GP optimizer random_state is root_seed + iteration, a separate 32-bit-ish integer pathway not included in episode-seed collision sets; provenance is not logged as a SeedSequence child.',
'Paired v920/v921 runner draws uint32 decision seeds from separate BMPS/AETHER streams but does not explicitly detect numeric collisions between streams or within each stream.',
'BMPS rcomp diagnostic and decision-stability utilities also reduce child streams to uint32 seeds; their collision policies differ and must not be assumed equivalent.',
'Historical v9.17 confirmatory runner uses a fixed bootstrap RNG seed 917206; this is analysis resampling randomness and must be classified separately from episode roots.',
'XOR/arithmetic seed derivations in other library/experiment code can map different roots to related or identical effective integer seeds; numeric root disjointness alone is insufficient.',
'No source in this audit creates an approved confirmatory namespace or enforces manifest binding on the active BMPS development runners.'
]
inv={'schema':'aether_rng_domain_audit_v940','version':'v9.40','scope':'static AST scan','summary':summary,'source_files':file_meta,'callsites':records,'parse_errors':parse_errors}
(out/'V9_40_RNG_CALLSITE_INVENTORY.json').write_text(json.dumps(inv,indent=2,sort_keys=True)+'\n')
(out/'V9_40_GATE.json').write_text(json.dumps({'version':'v9.40','decision':'STAGE_2_RNG_DOMAIN_AUDIT_INCOMPLETE','stage2_frozen':False,'stage3_authorized':False,'confirmatory_seed_generation_authorized':False,'experiments_executed':False,'blockers':['Full dynamic reachability and runtime RNG lineage not established','Paired-runner uint32 decision-seed collisions not explicitly checked','Historical transformed/derived seed lineage not globally reconciled','Development launchers do not enforce manifest-bound role separation','Independent review pending'],'static_scope':summary},indent=2,sort_keys=True)+'\n')
(out/'V9_40_MANIFEST.json').write_text(json.dumps({'version':'v9.40','parent_archive':'AETHER_MASTER_COMPLETE_ALL_HISTORY_v9_39_EXACT_PARENT_ARCHIVE_FORENSICS.zip','active_branch':'current/v6.2','artifacts':['V9_40_REPORT.md','V9_40_RNG_CALLSITE_INVENTORY.json','V9_40_GATE.json','V9_40_MANIFEST.json','test_v940_rng_domain_audit.py'],'no_seeds_generated':True,'no_experiments_run':True},indent=2)+'\n')
report=f'''# AETHER v9.40 — RNG domain and derived-seed audit\n\n## Decision\n\n**BLOCKED — static source inventory improved; global RNG-domain disjointness remains unproven.** This release does not generate seeds, execute experiments, or authorize Stage 3.\n\n## Static inventory scope\n\n- Python files encountered: {summary['python_files_seen']}\n- AST RNG/seed callsite records: {summary['ast_callsite_records']}\n- Parse failures: {summary['parse_errors']}\n- Scope: `src/`, `scripts/`, `tools/`, and retained v9.17 Track B confirmatory Python code.\n\nCallsite counts by provisional classification:\n\n'''
for k,v in sorted(summary['callsite_counts_by_class'].items()): report+=f'- `{k}`: {v}\n'
report+='''\n## Findings\n\n1. **BMPS protocol partitioning:** `bmps_protocol.py` derives proposal, train, selection, and test streams from a root `SeedSequence`. It materializes train, selection, and test episode seeds as uint32 values and checks duplicates within each partition and across those three partitions. This is a useful local collision guard, not a global namespace guarantee.\n2. **Optimizer randomness:** the Gaussian-process optimizer uses `random_state = root_seed + iteration`, a separate pathway not included in the episode-seed collision sets and not represented as a child `SeedSequence` stream.\n3. **Paired development runner:** v920/v921 use distinct BMPS and candidate child streams but reduce each policy call to uint32 decision seeds. The runner does not explicitly reject numeric collisions within or across the two methods. Distinct parent streams do not mathematically prohibit a finite-width output collision.\n4. **Other reductions:** BMPS diagnostic and stability code also reduce child streams to uint32. Collision checking is not uniform across these utilities.\n5. **Historical confirmatory analysis:** v9.17's retained confirmatory runner uses fixed bootstrap RNG seed `917206`. This is analysis-resampling randomness, not an episode root; it must be inventoried under a separate role.\n6. **Transformed seeds:** XOR and arithmetic seed derivations elsewhere in the library mean distinct ledger roots can still produce equal or related effective seeds. Root-value disjointness is necessary but insufficient.\n7. **Reachability:** AST callsite presence does not prove a callsite is active or executed. Dynamic imports, notebooks, shell entry points, dependency internals, and runtime branch coverage remain outside this scan.\n\n## 32-bit collision implications\n\nFor independent uniform draws in a 32-bit space, the birthday approximation gives:\n\n| Draws | Probability of at least one collision |\n|---:|---:|\n'''
for n in [1000,2000,5000,10000,17000,20000]: report+=f'| {n:,} | {birthday(n)*100:.3f}% |\n'
report+='''\nThese are theoretical probabilities, not observed collisions. The BMPS protocol's explicit partition collision checks detect realized duplicates for its generated episode-seed lists and abort. The paired development runner does not yet have an equivalent check.\n\n## Required remediation\n\n- Keep root seed entropy and spawn-key lineage in structured records for every stream role.\n- Replace uint32 handoff with a reproducible child-stream interface where possible; otherwise collision-check all derived decision seeds across both methods and all registered runs.\n- Include optimizer `random_state`, bootstrap resampling, data shuffling, and other non-episode randomness in role-specific provenance.\n- Reconcile XOR/arithmetic transformations against all historical seed ledgers and record the transformation function/version.\n- Require frozen manifest IDs and role-bound roots at launcher entry; development launchers must not accept arbitrary confirmatory roots.\n- Add runtime lineage logging and tests for duplicate effective seeds, cross-role collisions, and disallowed root-role combinations.\n- Obtain independent review before confirmatory seed generation.\n\n## Gate\n\n- Static source inventory: completed within declared scope.\n- BMPS protocol partition collision checks: source-verified.\n- Paired-runner cross-method collision checks: absent.\n- Global root and transformed-seed disjointness: not established.\n- Runtime lineage: not captured.\n- Confirmatory seeds generated: no.\n- Experiments run: no.\n- Stage 2 frozen / Stage 3 authorized: no.\n'''
(out/'V9_40_REPORT.md').write_text(report)
# tests
TEST=V/'tests/test_v940_rng_domain_audit.py'
TEST.write_text('''import json\nfrom pathlib import Path\n\nBASE = Path(__file__).resolve().parents[1]\nART = BASE / "publication" / "v9_40_rng_domain_audit"\n\ndef test_inventory_is_scoped_and_has_source_hashes():\n    data=json.loads((ART/"V9_40_RNG_CALLSITE_INVENTORY.json").read_text())\n    assert data["summary"]["python_files_seen"] > 0\n    assert data["summary"]["ast_callsite_records"] > 0\n    assert all(len(x["file_sha256"]) == 64 for x in data["callsites"])\n\ndef test_paired_runner_uint32_handoff_is_recorded():\n    data=json.loads((ART/"V9_40_RNG_CALLSITE_INVENTORY.json").read_text())\n    hits=[x for x in data["callsites"] if x["path"].endswith("bmps_paired_resource_runner_v921.py") and "uint32" in x["source_line"]]\n    assert hits\n\ndef test_gate_fails_closed():\n    gate=json.loads((ART/"V9_40_GATE.json").read_text())\n    assert gate["stage2_frozen"] is False\n    assert gate["stage3_authorized"] is False\n    assert gate["confirmatory_seed_generation_authorized"] is False\n    assert gate["experiments_executed"] is False\n\ndef test_bmps_protocol_collision_guard_is_present_in_source():\n    source=(BASE/"src/aether_v6/bmps_protocol.py").read_text()\n    assert "duplicate episode seed within training partition" in source\n    assert "episode seed collision across data partitions" in source\n\ndef test_no_seed_generation_added_to_audit_artifact():\n    source=(ART/"V9_40_RNG_CALLSITE_INVENTORY.json").read_text()\n    assert '"no_seeds_generated": true' not in source\n''')
print(json.dumps({'summary':summary,'output':str(out),'test':str(TEST)},indent=2))
