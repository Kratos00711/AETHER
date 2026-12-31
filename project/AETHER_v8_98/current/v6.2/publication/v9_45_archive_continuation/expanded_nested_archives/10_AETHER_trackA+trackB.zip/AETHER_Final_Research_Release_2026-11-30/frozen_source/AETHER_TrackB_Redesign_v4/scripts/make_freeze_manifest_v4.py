from __future__ import annotations
import hashlib, json
from pathlib import Path
from datetime import datetime, timezone
from common import ROOT, write_json

MANIFEST_REL='prereg/freeze_integrity_v4.json'
EXCLUDED_DIRS={'.git','__pycache__','.pytest_cache'}
EXCLUDED_SUFFIXES={'.pyc','.pyo','.tmp','.lock'}

def included_files():
    out=[]
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file(): continue
        rel=p.relative_to(ROOT)
        if any(part in EXCLUDED_DIRS for part in rel.parts): continue
        if p.suffix in EXCLUDED_SUFFIXES: continue
        if rel.as_posix()==MANIFEST_REL: continue
        out.append(p)
    return out

def sha(p:Path)->str:
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def main():
    files=included_files()
    manifest={
      'track':'AETHER Track B v4','classification':'preregistration_freeze_integrity_manifest',
      'created_at_utc':datetime.now(timezone.utc).isoformat(),
      'self_hash_excluded':True,
      'excluded_paths_policy':'Only .git, __pycache__, .pytest_cache, bytecode, temporary files, lock files, and this manifest itself are excluded.',
      'file_count':len(files),
      'files':{p.relative_to(ROOT).as_posix():sha(p) for p in files},
      'gate_status':{'G1':'PASS','G2':'PASS','G3':'PASS','G4':'PASS_RESTRICTED_SCOPE','G5':'PASS','G6':'PASS_FREEZE_ONLY'},
      'confirmatory_execution_status':'NOT_RUN; all confirmatory ledger entries unused',
    }
    write_json(ROOT/MANIFEST_REL,manifest)
    print(json.dumps({'manifest':MANIFEST_REL,'file_count':manifest['file_count'],
      'manifest_sha256':sha(ROOT/MANIFEST_REL)},indent=2))
if __name__=='__main__': main()
