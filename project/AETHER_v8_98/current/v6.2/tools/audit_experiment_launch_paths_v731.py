#!/usr/bin/env python3
"""Static import/call-graph inventory for experiment-to-adapter paths (v7.31).

Bounded static analysis: resolves local aether_v6 imports and scans reachable
module ASTs for registered adapter imports/calls. It does not prove runtime
control flow, dynamic dispatch, or that a call executes.
"""
from __future__ import annotations
import argparse, ast, hashlib, json
from pathlib import Path
FAMILY_ENTRYPOINTS = {
 "bandit":("bandit_pipeline_v681_v682",("run_bandit_comparator_episode",)),
 "voc":("voc_pipeline_v683_v684",("run_voc_comparator_episode",)),
 "bmps":("bmps_pipeline_v691",("run_bmps_full_pipeline",)),
 "bamcp":("search_pipeline_v687_v688",("run_bamcp_search_pipeline",)),
 "uct":("search_pipeline_v687_v688",("run_uct_search_pipeline",)),
 "exact_dp":("advanced_baseline_pipeline_v692_v693",("run_exact_dp_decision_pipeline",)),
 "dqn":("dqn_spawn_worker_v709",("run_dqn_spawn_worker",)),
}

def call_name(node):
 if isinstance(node,ast.Name): return node.id
 if isinstance(node,ast.Attribute):
  base=call_name(node.value); return f"{base}.{node.attr}" if base else node.attr
 return ""
def module_path(root,module):
 if not module.startswith("aether_v6"): return None
 rel=module.split(".")[1:]; base=root/"src"/"aether_v6"
 if not rel: return base/"__init__.py"
 f=base.joinpath(*rel).with_suffix(".py")
 if f.is_file(): return f
 q=base.joinpath(*rel)/"__init__.py"
 return q if q.is_file() else None
def imports(tree,current_module):
 out=[]
 for n in ast.walk(tree):
  if isinstance(n,ast.Import):
   out.extend((a.name,"import") for a in n.names if a.name.startswith("aether_v6"))
  elif isinstance(n,ast.ImportFrom):
   mod=n.module or ""
   if n.level:
    parts=current_module.split(".")[:-n.level+1]; mod=".".join(parts+([mod] if mod else []))
   if mod.startswith("aether_v6"): out.append((mod,"from_import"))
 return out
def audit_one(root,path):
 rel=path.relative_to(root).as_posix(); raw=path.read_bytes(); queue=[(path,None)]; seen={}; edges=[]; unresolved=[]; dynamic=[]; calls=[]
 experiment_tree=ast.parse(raw.decode("utf-8")); direct_imports=[]; alias_to_module={}; direct_symbol_calls=[]
 for node in ast.walk(experiment_tree):
  if isinstance(node,ast.ImportFrom) and (node.module or "").startswith("aether_v6"):
   for alias in node.names:
    local=alias.asname or alias.name; alias_to_module[local]=(node.module,alias.name)
    direct_imports.append({"module":node.module,"symbol":alias.name,"local_name":local})
  elif isinstance(node,ast.Import):
   for alias in node.names:
    if alias.name.startswith("aether_v6"):
     local=alias.asname or alias.name.split(".")[0]
     alias_to_module[local]=(alias.name,None); direct_imports.append({"module":alias.name,"symbol":None,"local_name":local})
 for node in ast.walk(experiment_tree):
  if isinstance(node,ast.Call):
   cn=call_name(node.func); root_name=cn.split(".")[0]
   if root_name in alias_to_module:
    mod,symbol=alias_to_module[root_name]
    direct_symbol_calls.append({"module":mod,"imported_symbol":symbol,"call_expression":cn,"line":node.lineno})
 experiment_tree=ast.parse(raw.decode("utf-8")); direct_imports=[]; alias_to_module={}; direct_symbol_calls=[]
 for node in ast.walk(experiment_tree):
  if isinstance(node,ast.ImportFrom) and (node.module or "").startswith("aether_v6"):
   for alias in node.names:
    local=alias.asname or alias.name; alias_to_module[local]=(node.module,alias.name)
    direct_imports.append({"module":node.module,"symbol":alias.name,"local_name":local})
  elif isinstance(node,ast.Import):
   for alias in node.names:
    if alias.name.startswith("aether_v6"):
     local=alias.asname or alias.name.split(".")[0]
     alias_to_module[local]=(alias.name,None); direct_imports.append({"module":alias.name,"symbol":None,"local_name":local})
 for node in ast.walk(experiment_tree):
  if isinstance(node,ast.Call):
   cn=call_name(node.func); root_name=cn.split(".")[0]
   if root_name in alias_to_module:
    mod,symbol=alias_to_module[root_name]
    direct_symbol_calls.append({"module":mod,"imported_symbol":symbol,"call_expression":cn,"line":node.lineno})
 while queue:
  f,mod=queue.pop(0); key=str(f.resolve())
  if key in seen: continue
  try: data=f.read_bytes(); tree=ast.parse(data.decode('utf-8'))
  except Exception as e: unresolved.append({"path":str(f),"reason":type(e).__name__}); continue
  name=mod or "experiment:"+rel
  seen[key]={"path":str(f.relative_to(root)) if f.is_relative_to(root) else str(f),"module":name,"sha256":hashlib.sha256(data).hexdigest()}
  for n in ast.walk(tree):
   if isinstance(n,ast.Call):
    cn=call_name(n.func); calls.append(cn)
    if cn in {"eval","exec","__import__"} or cn.startswith("importlib."): dynamic.append({"module":name,"call":cn})
  for imp,kind in imports(tree,name if name.startswith("aether_v6") else "aether_v6"):
   target=module_path(root,imp)
   if target is None: unresolved.append({"from":name,"import":imp,"reason":"local_module_not_resolved"})
   else: edges.append({"from":name,"to":imp,"kind":kind}); queue.append((target,imp))
 mods={v["module"] for v in seen.values()}; family={}
 for fam,(mod,funcs) in FAMILY_ENTRYPOINTS.items():
  reachable=f"aether_v6.{mod}" in mods or any(e["to"]==f"aether_v6.{mod}" for e in edges)
  hits=[fn for fn in funcs if any(c==fn or c.endswith("."+fn) for c in calls)]
  family[fam]={"adapter_module_import_reachable":reachable,"entrypoint_names_referenced":hits,
   "status":"entrypoint_symbol_referenced" if hits else "adapter_module_import_reachable_no_entrypoint_call" if reachable else "not_found_in_resolved_import_graph"}
 return {"experiment":rel,"sha256":hashlib.sha256(raw).hexdigest(),"direct_aether_imports":direct_imports,
  "direct_imported_symbol_calls":direct_symbol_calls,"resolved_local_modules":sorted(seen.values(),key=lambda x:x["module"]),
  "resolved_import_edges":edges,"registered_family_paths":family,"dynamic_execution_calls":dynamic,
  "unresolved_imports":unresolved,"static_reachability_only":True,"runtime_execution_reviewed":False}
def build(root):
 entries=[audit_one(root,f) for f in sorted((root/"experiments").glob("*.py"))]; counts={}
 for fam in FAMILY_ENTRYPOINTS:
  counts[fam]={s:sum(e["registered_family_paths"][fam]["status"]==s for e in entries) for s in ("entrypoint_symbol_referenced","adapter_module_import_reachable_no_entrypoint_call","not_found_in_resolved_import_graph")}
 return {"schema":"aether.experiment-launch-path-audit.v731","status":"bounded_static_import_graph_review_runtime_unverified","experiment_scripts":len(entries),"registered_families":list(FAMILY_ENTRYPOINTS),"family_path_counts":counts,"entries":entries,"limitations":["Static import/call reachability does not prove runtime execution.","Aliases, dynamic imports, reflection, generated code, notebooks, shell scripts and external launchers may be unresolved.","An entrypoint symbol reference can be unreachable under runtime control flow.","No experiment script or comparator pipeline was executed."],"confirmatory_authorization":False}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]); ap.add_argument('--output',type=Path); a=ap.parse_args(); root=a.root.resolve(); r=build(root); out=a.output or root/'diagnostics/experiment_launch_path_audit_v731.json'; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,indent=2)+'\n'); print(json.dumps({"output":str(out),"scripts":r["experiment_scripts"],"family_path_counts":r["family_path_counts"]},indent=2))
if __name__=='__main__': main()
