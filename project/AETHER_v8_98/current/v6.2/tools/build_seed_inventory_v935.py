#!/usr/bin/env python3
"""Rebuild the v9.35 static seed/RNG candidate inventory using ripgrep. No RNG is instantiated."""
import argparse, hashlib, json, re, subprocess
from pathlib import Path
GLOBS=['*.json','*.csv','*.md','*.txt','*.py','*.yaml','*.yml','*.toml','*.sh','*.cpp','*.h']
KEY=re.compile(r'''(?i)["']?(seed|random_state|random_seed|root_seed|master_seed|base_seed|rng_seed|search_seed|evaluation_seed|eval_seed|train_seed|validation_seed|test_seed)["']?\s*[:=]\s*["']?(-?\d{1,18})''')
API=re.compile(r'(?i)\b(np\.random\.seed|numpy\.random\.seed|random\.seed|manual_seed|SeedSequence|default_rng|RandomState|Generator|PCG64|MT19937)\b')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def classify(p):
 s=p.replace('\\','/').lower()
 if any(x in s for x in ('confirmatory','prospective','heldout','held_out')):return 'prospective_or_heldout_unverified'
 if 'validation' in s or 'valid' in s:return 'validation_or_tuning'
 if 'train' in s:return 'training'
 if 'test' in s or 'evaluation' in s or 'eval_' in s:return 'historical_test_or_evaluation'
 if '/tests/' in s or '/test_' in s or '/diagnostics/' in s or '/dev/' in s or 'pilot' in s or 'smoke' in s:return 'development'
 if any(x in s for x in ('historical','archive','tracka','trackb')):return 'historical_unresolved'
 return 'unknown'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();root=a.root.resolve()
 cmd=['rg','-n','--no-heading','-g','*.json','-g','*.csv','-g','*.md','-g','*.txt','-g','*.py','-g','*.yaml','-g','*.yml','-g','*.toml','-g','*.sh','-g','*.cpp','-g','*.h','-g','!**/__pycache__/**','-g','!**/v9_35_seed_inventory/**','-g','!**/AETHER_COMPLETE_SEED_CANDIDATE_INVENTORY.json',r'(?i)(seed|random_state|random_seed|SeedSequence|default_rng|manual_seed|np\.random\.seed|random\.seed)',str(root)]
 # Archive-wide scans can encounter legacy files that are not valid in the
 # Windows active code page. ripgrep emits UTF-8; replace undecodable bytes so
 # one historical artifact cannot abort the inventory.
 run=subprocess.run(cmd,text=True,encoding='utf-8',errors='replace',capture_output=True,check=False)
 if run.returncode not in (0,1):raise RuntimeError(run.stderr)
 files={}; literals=[];apis=[]
 for row in run.stdout.splitlines():
  m=re.match(r'^(.*?):(\d+):(.*)$',row)
  if not m:continue
  path,ln,txt=m.group(1),int(m.group(2)),m.group(3);files.setdefault(path,[]).append(ln)
  for k,v in KEY.findall(txt):literals.append({'source':path,'line':ln,'key':k,'value':v})
  if API.search(txt):apis.append({'source':path,'line':ln,'snippet':txt[:240]})
 manifest=[]
 for p,locs in sorted(files.items()):
  q=Path(p)
  if q.is_file():manifest.append({'source':str(q.relative_to(root)),'bytes':q.stat().st_size,'sha256':sha(q),'matching_lines':len(set(locs)),'classification':classify(str(q.relative_to(root)))})
 vals={}
 for x in literals:vals.setdefault(x['value'],[]).append({'source':x['source'],'line':x['line'],'key':x['key']})
 repeated={k:v for k,v in vals.items() if len({z['source'] for z in v})>1}
 expanded_hashes=set()
 expansion_manifest=root/'AETHER_RECURSIVE_ARCHIVE_EXPANSION'/'RECURSIVE_ARCHIVE_INVENTORY.json'
 if expansion_manifest.is_file():
  try:
   expansion=json.loads(expansion_manifest.read_text(encoding='utf-8'))
   expanded_hashes={x['sha256'] for x in expansion.get('archives',[]) if x.get('status')=='expanded'}
  except Exception:
   expanded_hashes=set()
 zips=[]
 for q in root.rglob('*.zip'):
  if not q.is_file():
   continue
  if q.parent.resolve()==root.resolve() and q.name.startswith('AETHER_MASTER_COMPLETE_ALL_HISTORY'):
   continue
  digest=sha(q)
  zips.append({'source':str(q.relative_to(root)),'bytes':q.stat().st_size,'sha256':digest,'status':('expanded_by_content_hash' if digest in expanded_hashes else 'hashed_not_expanded')})
 counts={}
 for x in manifest:counts[x['classification']]=counts.get(x['classification'],0)+1
 out={'schema_version':'1.0','audit':'AETHER archive-wide seed/RNG source inventory (ripgrep candidate pass)','workspace_root':str(root),'candidate_files_with_seed_or_rng_mentions':len(files),'candidate_matching_lines':len(run.stdout.splitlines()),'explicit_seed_literal_occurrences':len(literals),'rng_api_occurrences':len(apis),'classification_file_counts':counts,'candidate_file_hashes':manifest,'explicit_seed_literals':literals,'repeated_explicit_seed_values_across_sources':repeated,'rng_api_hits':apis,'nested_archives':zips,'excluded_or_unparsed':['Binary/compressed result files, notebooks and oversized artifacts not comprehensively parsed.','Non-ZIP compressed formats and binaries were not semantically decoded.','Prose mentions and generic keys can be false positives requiring semantic review.'],'limitations':['Static pattern inventory does not prove runtime stream disjointness.','Repeated literals may be unrelated; distinct literals may overlap through derivation or shared RNG state.','Path classification is provisional.'],'confirmatory_seed_generation_performed':False,'experiments_executed':False,'gate':'BLOCKED_NOT_DISJOINTNESS_CERTIFIED'}
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('candidate_file_hashes','explicit_seed_literals','repeated_explicit_seed_values_across_sources','rng_api_hits')},indent=2))
if __name__=='__main__':main()
