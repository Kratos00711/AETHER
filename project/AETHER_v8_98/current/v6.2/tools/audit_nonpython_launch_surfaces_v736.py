#!/usr/bin/env python3
"""Inventory non-Python experiment launch surfaces without executing them."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path

RULES={
 "shell": re.compile(r"(?:python(?:3(?:\.\d+)?)?|pytest|jupyter|papermill|bash|sh)\b|experiments/|aether_v6",re.I),
 "notebook": re.compile(r"(?:%run|!python|subprocess|experiments/|aether_v6|pytest)",re.I),
 "workflow_or_task": re.compile(r"(?:python|pytest|experiments/|aether_v6|run_tests|make)",re.I),
 "build_config": re.compile(r"(?:python|pytest|experiments/|aether_v6|entry_points|console_scripts)",re.I),
}
EXTENSIONS={".sh":"shell",".bash":"shell",".zsh":"shell",".ipynb":"notebook",".yml":"workflow_or_task",".yaml":"workflow_or_task",".toml":"build_config",".ini":"build_config"}
SPECIAL={"Makefile":"build_config","Dockerfile":"build_config","tox.ini":"build_config","noxfile.py":"build_config"}
EXCLUDE={".git","__pycache__",".pytest_cache","source_archives"}

def classify(path): return SPECIAL.get(path.name,EXTENSIONS.get(path.suffix.lower()))
def scan(root):
 items=[]
 for path in sorted(root.rglob('*')):
  if not path.is_file() or any(part in EXCLUDE for part in path.parts): continue
  kind=classify(path)
  if not kind: continue
  rel=path.relative_to(root).as_posix(); raw=path.read_bytes(); hits=[]; parse_status="text_scan"
  try:
   text=raw.decode('utf-8')
   if kind=="notebook":
    obj=json.loads(text); parse_status="json_valid"
    for i,cell in enumerate(obj.get('cells',[])):
     if cell.get('cell_type')!="code": continue
     source=''.join(cell.get('source',[]))
     if RULES[kind].search(source): hits.append({"cell":i,"matched_lines":[line[:240] for line in source.splitlines() if RULES[kind].search(line)]})
   else:
    for i,line in enumerate(text.splitlines(),1):
     if RULES[kind].search(line): hits.append({"line":i,"text":line[:240]})
  except Exception as exc: parse_status=f"unreadable_or_invalid:{type(exc).__name__}"
  items.append({"path":rel,"surface":kind,"sha256":hashlib.sha256(raw).hexdigest(),"size_bytes":len(raw),"parse_status":parse_status,"launch_signals":hits})
 return {"schema":"aether.nonpython-launch-surface-audit.v736","status":"static_inventory_only_not_execution_proof","files_scanned":len(items),"files_with_launch_signals":sum(bool(x['launch_signals']) for x in items),"items":items,"limitations":["Text matches are candidate launch signals, not proof that commands execute.","Generated files, remote CI configuration, external schedulers and ignored/unavailable files are outside this inventory.","Notebook code cells were parsed but never executed.","No experiments or confirmatory runs were launched."]}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]); ap.add_argument('--output',type=Path); a=ap.parse_args(); root=a.root.resolve(); report=scan(root); out=a.output or root/'diagnostics/nonpython_launch_surface_audit_v736.json'; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps({"output":str(out),"files_scanned":report['files_scanned'],"files_with_launch_signals":report['files_with_launch_signals']},indent=2))
if __name__=='__main__': main()
