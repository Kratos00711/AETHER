#!/usr/bin/env python3
"""Compare lifecycle phase declarations with adapter source instrumentation (v7.32)."""
from __future__ import annotations
import argparse, ast, json
from pathlib import Path
from aether_v6.comparator_eligibility_v714 import LIFECYCLE_COVERAGE
ADAPTERS={
 "bandit":"bandit_pipeline_v681_v682.py", "voc":"voc_pipeline_v683_v684.py",
 "bmps":"bmps_pipeline_v691.py", "bamcp":"search_pipeline_v687_v688.py",
 "uct":"search_pipeline_v687_v688.py", "exact_dp":"advanced_baseline_pipeline_v692_v693.py",
 "dqn":"advanced_baseline_pipeline_v692_v693.py",
}
def dotted(n):
 if isinstance(n,ast.Name): return n.id
 if isinstance(n,ast.Attribute): return dotted(n.value)+"."+n.attr
 return ""
def inspect(root,family,filename):
 path=root/'src/aether_v6'/filename; source=path.read_text(); tree=ast.parse(source)
 phase_calls=[]; plan_required=[]; dynamic_phase_dispatch=False; recorder_calls=[]
 for n in ast.walk(tree):
  if isinstance(n,ast.Call):
   name=dotted(n.func)
   if name.endswith('PhaseCall') and n.args and isinstance(n.args[0],ast.Constant) and isinstance(n.args[0].value,str): phase_calls.append(n.args[0].value)
   if name.endswith('PipelinePlan'):
    for kw in n.keywords:
     if kw.arg=='required_phases' and isinstance(kw.value,(ast.Tuple,ast.List)):
      plan_required.extend(x.value for x in kw.value.elts if isinstance(x,ast.Constant) and isinstance(x.value,str))
   if name.endswith('run_phase'):
    recorder_calls.append({'line':n.lineno,'phase_argument':ast.unparse(n.args[0]) if n.args else None})
    if not n.args or not isinstance(n.args[0],ast.Constant): dynamic_phase_dispatch=True
 phase_calls=sorted(set(phase_calls)); plan_required=sorted(set(plan_required))
 declared=set(LIFECYCLE_COVERAGE[family]['required_phases'])
 found=set(phase_calls)|set(plan_required)
 if dynamic_phase_dispatch: status='dynamic_phase_dispatch_requires_runtime_trace'
 elif declared.issubset(found): status='declared_required_phases_found_in_adapter_source'
 else: status='source_phase_name_gap'
 return {'family':family,'adapter_source':f'src/aether_v6/{filename}','sha256':__import__('hashlib').sha256(path.read_bytes()).hexdigest(),
  'registry_required_phases':sorted(declared),'phasecall_literal_names':phase_calls,'pipelineplan_required_phase_literals':plan_required,
  'recorder_run_phase_calls':recorder_calls,'dynamic_phase_dispatch':dynamic_phase_dispatch,'source_check_status':status,
  'missing_required_phase_names_in_source':sorted(declared-found),
  'note':'Static source names do not prove that every phase executes or that timers enclose the correct work.'}
def build(root):
 return {'schema':'aether.lifecycle-source-phase-audit.v732','status':'static_source_crosscheck_runtime_phase_execution_unverified',
  'families':[inspect(root,f,n) for f,n in ADAPTERS.items()],
  'limitations':['Source declarations and literal PhaseCall names are not runtime traces.','BMPS uses a dynamic phase_runner name and therefore requires runtime phase logs for complete proof.','DQN checkpoint setup/logging are conditional on configured checkpoint paths.','No confirmatory experiments were run.']}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]); ap.add_argument('--output',type=Path); a=ap.parse_args(); root=a.root.resolve(); r=build(root); out=a.output or root/'diagnostics/lifecycle_source_phase_audit_v732.json'; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,indent=2)+'\n'); print(json.dumps({'output':str(out),'families':[{x['family']:x['source_check_status']} for x in r['families']]},indent=2))
if __name__=='__main__': main()
