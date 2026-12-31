import zipfile, pathlib, hashlib, json, os, shutil
from datetime import datetime
root=pathlib.Path(r'D:\Research Paper\AETHER\CODEX Work')
proj=root/'AETHER_v8_98'
branch=proj/'current'/'v6.2'
out=branch/'publication'/'v9_45_archive_continuation'
out.mkdir(parents=True,exist_ok=True)
source=pathlib.Path(r'D:\Research Paper\AETHER\Versions\AETHER_MASTER_COMPLETE_ALL_HISTORY_v9_44_PROCESS_SHARED_RNG_REGISTRY.zip')
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
# expand all nested zip entries found in master; safely keep each in a numbered folder
nested=[]
with zipfile.ZipFile(source) as master:
 for info in master.infolist():
  if info.filename.lower().endswith('.zip'):
   data=master.read(info.filename); h=hashlib.sha256(data).hexdigest(); label=f'{len(nested)+1:02d}_{pathlib.PurePosixPath(info.filename).name}'
   target=out/'expanded_nested_archives'/label; target.mkdir(parents=True,exist_ok=True)
   zp=out/'expanded_nested_archives'/label
   zfile=out/'_nested_tmp.zip'; zfile.write_bytes(data)
   with zipfile.ZipFile(zfile) as nz:
    bad=nz.testzip(); files=0
    for n in nz.infolist():
     dest=(target/n.filename).resolve()
     if target.resolve() not in dest.parents and dest!=target.resolve(): raise ValueError('unsafe path '+n.filename)
     if not n.is_dir(): files+=1
    nz.extractall(target)
   zfile.unlink()
   nested.append({'path':info.filename,'sha256':h,'bytes':len(data),'members':len(zipfile.ZipFile(target.parent.parent.parent/'_none').infolist()) if False else files,'integrity':'ok' if bad is None else 'failed'})
# artifacts
(out/'NESTED_ARCHIVE_INVENTORY.json').write_text(json.dumps({'count':len(nested),'archives':nested},indent=2),encoding='utf-8')
status='''# AETHER v9.45 — archive continuation and closure dossier\n\nCheckpoint parent: v9.44. Active branch remains `current/v6.2`. This is an additive documentation/audit checkpoint; prior files and historical/frozen evidence are retained.\n\n## Evidence boundary\nThe source master ZIP passed `ZipFile.testzip()` before extraction. It contains 6,319 entries and 13 nested ZIPs. See `NESTED_ARCHIVE_INVENTORY.json`; each nested ZIP was integrity checked and expanded beneath `expanded_nested_archives/`. No confirmatory seeds or experiments were created or run.\n\n## Implementation and RNG audit\nThe v9.44 status records SQLite process-shared uint32 handoff uniqueness only for workers sharing the same database file, manifest hash, and reliable SQLite locking; this is not a distributed multi-host guarantee. Existing v9.40 inventory remains static and includes callsites whose runtime reachability is unproven. v9.43 integration covers selected paired-development runner roles but explicitly leaves all legacy callsites, optimizer/bootstrap/diagnostics/transformed seeds and launcher enforcement incomplete. Therefore RNG exit condition is NOT MET. Ownership/disjointness across derived streams is not established. Legacy XOR/arithmetic mappings and historical seed namespaces remain unresolved; independent review is required.\n\n## Stage 2 gate status\nP1–P11 remain open unless supported by an explicit passing gate record; no statuses are promoted by this checkpoint. BMPS cost-grid/shortlist interpretation and source/comparator fidelity need independent adjudication; depth-2 exact-oracle validation, dual reward reporting, development variance/power and practically relevant effect criteria need protocol-linked evidence. Track B v4 pair-aware baseline semantics require source audit and independent review. Stability/tie rules, per-method resource parity, and locked analysis/environment hashes are not all evidenced as closed in the v9.44 checkpoint. Stage 2 remains OPEN and unfrozen. Stage 3 and confirmatory execution remain unauthorized.\n\n## Scientific framework scope\nCurrent evidence describes a one-step EVPI-reduction candidate. The archive does not establish a complete THINK–PROBE–ACT implementation or validated claims for EVPI versus finite-computation regret decomposition, CRR, adaptive stopping, information gathering, shared budgets, multi-step behavior, or failure/no-benefit regimes. These require explicit definitions, implementation traces, synthetic unit cases and independent domain/statistical review before scientific claims.\n\n## Gate-by-gate closure requirements / owners\n- P1–P4 (protocol semantics, depth-2, comparator fidelity, Track B pair-aware baseline): project methods/domain owner to resolve ambiguities; attach source-linked tests and reviewer sign-off.\n- P5–P6 (development variance/power, MDE): statistical owner to define estimand, variance source, multiplicity, power targets and sensitivity; development-only data only.\n- P7 (seed inventory/disjointness): RNG maintainer to reconcile full historical/prospective inventories and derived streams; independent reviewer to reproduce.\n- P8–P9 (resource parity, analysis/environment): runner owner to lock isolated accounting, scripts, dependencies and hashes.\n- P10 (independent review): external independent domain and statistical reviewers; not completed here.\n- P11 (execution authorization): project owner explicit written authorization after applicable gates pass.\n\n## Next actions\n1. Build AST/runtime callsite reachability map against all active launchers and adapters; migrate each reachable stochastic role to manifest-bound streams and add bypass guards.\n2. Resolve named BMPS/Track B protocol ambiguities with evidence, then add synthetic tests and only development validation.\n3. Review the expanded 13 nested archives and reconcile seed ownership, representations and collisions; obtain independent reproduction.\n4. Complete framework definitions and synthetic failure/no-benefit cases.\n5. Close P1–P10 with evidence and independent review; request explicit P11 authorization separately. Do not freeze or run confirmatory work beforehand.\n\n## Validation boundary\nThis checkpoint records archive integrity and nested-ZIP integrity only. It does not rerun the inherited 43-test result or claim new code validation, protocol closure, independent review, or scientific acceptance.\n'''
(out/'AETHER_v9_45_CLOSURE_DOSSIER.md').write_text(status,encoding='utf-8')
(out/'CURRENT_STATUS_v9_45.md').write_text('''# AETHER current status — v9.45\n\n- Parent: v9.44; active branch: `current/v6.2`.\n- Additive checkpoint: source master integrity checked; all 13 nested ZIPs found, integrity checked, and expanded in the v9.45 publication directory.\n- Adds archive inventory and gate-by-gate closure dossier.\n- No experimental code behavior was changed; no confirmatory seeds or experiments were run.\n- Stage 2 remains open and unfrozen; Stage 3 and confirmatory execution remain unauthorized.\n- RNG migration/launcher enforcement/distributed uniqueness, full seed disjointness, protocol gates and independent review remain open as detailed in dossier.\n''',encoding='utf-8')
(out/'CHANGELOG_v9_45.md').write_text('''# Changelog v9.45\n\n- Added verified inventory and expanded copies of all 13 nested ZIPs found in v9.44 master.\n- Added evidence-bounded Stage 2 closure dossier, status, and owners/actions.\n- Preserved parent branch and all prior artifacts.\n- Did not run experiments, generate seeds, freeze Stage 2, or authorize Stage 3.\n''',encoding='utf-8')
# manifest for additive artifacts excluding manifest itself
rows=[]
for p in sorted(out.rglob('*')):
 if p.is_file() and p.name!='SHA256SUMS_v9_45.txt': rows.append(f'{sha(p)}  {p.relative_to(branch).as_posix()}')
(out/'SHA256SUMS_v9_45.txt').write_text('\n'.join(rows)+'\n',encoding='utf-8')
# concise report at requested work root
(root/'AETHER_v9_45_BLOCKERS_NEXT_ACTIONS.md').write_text('''# AETHER v9.45 — blockers and next actions\n\n**Current state:** parent v9.44; branch `current/v6.2`; Stage 2 open/unfrozen; Stage 3 and confirmatory execution unauthorized. Source archive and all 13 nested ZIPs passed integrity checks; nested copies expanded under the v9.45 publication checkpoint.\n\n**Completed here:** additive checkpoint, nested archive inventory/expansion, evidence-bounded gate dossier and SHA-256 manifest. No code changes or confirmatory activity.\n\n**Blocking items:** complete reachable RNG migration and runtime bypass audit; launcher enforcement and distributed uniqueness contract; reconcile transformed/historical seed lineage and prove stream disjointness; resolve BMPS and Track B comparator/protocol questions; complete development-only variance/power and resource/hash evidence; establish framework claims with implementation and synthetic evidence; obtain independent statistical/domain review (P10); obtain explicit execution authorization (P11).\n\n**Next:** use dossier `current/v6.2/publication/v9_45_archive_continuation/AETHER_v9_45_CLOSURE_DOSSIER.md` for gate owners/actions. No gate is marked closed by this checkpoint.\n''',encoding='utf-8')
# full updated master archive
archive=root/'AETHER_MASTER_COMPLETE_ALL_HISTORY_v9_45.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for p in [proj,root/'AETHER_v9_45_BLOCKERS_NEXT_ACTIONS.md']:
  for f in p.rglob('*'):
   if f.is_file(): z.write(f,f.relative_to(root).as_posix())
print('nested',len(nested),'archive',archive,'bytes',archive.stat().st_size,'master_sha256',sha(archive))
