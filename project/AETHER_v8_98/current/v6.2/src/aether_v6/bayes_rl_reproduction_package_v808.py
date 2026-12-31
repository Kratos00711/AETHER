"""Hash-pinned reproduction manifests and independent-rerun comparators."""
from __future__ import annotations
import hashlib,json,platform,sys
from importlib import metadata as importlib_metadata
from pathlib import Path
SCHEMA="aether.bbrl.reproduction_manifest.v808"
def canonical_sha256(obj)->str:
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def sha256_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()
def build_manifest(*,run_id:str,configuration:dict,case_set:dict,seed_schedule:list[int],artifacts:dict[str,str],source_identity:dict|None=None)->dict:
    if not isinstance(run_id,str) or not run_id.strip(): raise ValueError("run_id required")
    if not isinstance(configuration,dict) or not isinstance(case_set,dict): raise TypeError("configuration and case_set must be objects")
    if not isinstance(seed_schedule,list) or not seed_schedule or any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in seed_schedule): raise ValueError("seed_schedule must be nonempty nonnegative integers")
    if len(seed_schedule)!=len(set(seed_schedule)): raise ValueError("seed schedule contains duplicates")
    if not isinstance(artifacts,dict) or not artifacts: raise ValueError("artifacts must be nonempty path-to-sha256 mapping")
    for name,digest in artifacts.items():
        if not isinstance(name,str) or not name or Path(name).is_absolute() or ".." in Path(name).parts: raise ValueError("artifact paths must be safe relative paths")
        if not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest): raise ValueError("artifact digest must be lowercase SHA-256")
    source_identity=source_identity or {"kind":"python_reference","source_commit":None,"native_binary_sha256":None}
    if not isinstance(source_identity,dict): raise TypeError("source_identity must be object")
    if source_identity.get("kind") not in {"python_reference","native"}: raise ValueError("source_identity kind must be python_reference or native")
    if source_identity.get("kind")=="native":
        commit=source_identity.get("source_commit"); binary=source_identity.get("native_binary_sha256")
        if not isinstance(commit,str) or len(commit)!=40 or any(c not in "0123456789abcdef" for c in commit): raise ValueError("native source identity requires full lowercase commit SHA")
        if not isinstance(binary,str) or len(binary)!=64 or any(c not in "0123456789abcdef" for c in binary): raise ValueError("native source identity requires binary SHA-256")
    body={"schema":SCHEMA,"run_id":run_id,"configuration":configuration,"configuration_sha256":canonical_sha256(configuration),"case_set":case_set,"case_set_sha256":canonical_sha256(case_set),"seed_schedule":seed_schedule,"seed_schedule_sha256":canonical_sha256(seed_schedule),"artifacts":dict(sorted(artifacts.items())),"source_identity":source_identity,"runtime":{"python":sys.version.split()[0],"implementation":platform.python_implementation(),"platform":platform.platform(),"packages":{name:(importlib_metadata.version(name) if any(d.metadata.get("Name","").lower()==name.lower() for d in importlib_metadata.distributions()) else None) for name in ("numpy","scipy","pytest","opencv-python")}},"reproduction_level":"manifest_only_until_artifacts_verified","scientific_claims":{"native_parity":False,"confirmatory_status":False}}
    body["manifest_sha256"]=canonical_sha256(body)
    return body
def verify_manifest(manifest:dict,artifact_root:str|Path,*,require_all_artifacts:bool=True)->dict:
    if not isinstance(manifest,dict) or manifest.get("schema")!=SCHEMA: raise ValueError("unsupported reproduction manifest")
    claimed=manifest.get("manifest_sha256"); body={k:v for k,v in manifest.items() if k!="manifest_sha256"}
    if canonical_sha256(body)!=claimed: raise ValueError("manifest digest mismatch")
    if manifest.get("configuration_sha256")!=canonical_sha256(manifest.get("configuration")): raise ValueError("configuration digest mismatch")
    if manifest.get("case_set_sha256")!=canonical_sha256(manifest.get("case_set")): raise ValueError("case-set digest mismatch")
    if manifest.get("seed_schedule_sha256")!=canonical_sha256(manifest.get("seed_schedule")): raise ValueError("seed-schedule digest mismatch")
    root=Path(artifact_root).resolve(); checked=[]; missing=[]; mismatched=[]
    for rel,expected in manifest.get("artifacts",{}).items():
        path=(root/rel).resolve()
        if root not in path.parents: raise ValueError("artifact path escapes root")
        if not path.is_file(): missing.append(rel); continue
        actual=sha256_file(path); checked.append(rel)
        if actual!=expected: mismatched.append(rel)
    if require_all_artifacts and (missing or mismatched): raise ValueError(f"artifact verification failed missing={missing} mismatched={mismatched}")
    return {"valid":not mismatched and (not require_all_artifacts or not missing),"manifest_sha256":claimed,"artifacts_checked":checked,"missing":missing,"mismatched":mismatched,"reproduction_level":"artifact_verified" if not missing and not mismatched else "incomplete"}
def compare_independent_rerun(reference:dict,candidate:dict)->dict:
    if not isinstance(reference,dict) or not isinstance(candidate,dict): raise TypeError("manifests must be objects")
    for label,m in (("reference",reference),("candidate",candidate)):
        if m.get("schema")!=SCHEMA: raise ValueError(f"{label} manifest schema mismatch")
        body={k:v for k,v in m.items() if k!="manifest_sha256"}
        if m.get("manifest_sha256")!=canonical_sha256(body): raise ValueError(f"{label} manifest digest mismatch")
        if m.get("configuration_sha256")!=canonical_sha256(m.get("configuration")): raise ValueError(f"{label} configuration digest mismatch")
        if m.get("case_set_sha256")!=canonical_sha256(m.get("case_set")): raise ValueError(f"{label} case-set digest mismatch")
        if m.get("seed_schedule_sha256")!=canonical_sha256(m.get("seed_schedule")): raise ValueError(f"{label} seed-schedule digest mismatch")
    checks={"configuration_sha256":reference.get("configuration_sha256")==candidate.get("configuration_sha256"),"case_set_sha256":reference.get("case_set_sha256")==candidate.get("case_set_sha256"),"seed_schedule_sha256":reference.get("seed_schedule_sha256")==candidate.get("seed_schedule_sha256"),"artifact_map":reference.get("artifacts")==candidate.get("artifacts"),"source_identity":reference.get("source_identity")==candidate.get("source_identity")}
    exact=all(checks.values())
    return {"checks":checks,"exact_manifest_equivalence":exact,"interpretation":"manifest_identity_comparison_only; output equivalence requires separately compared result artifacts","output_equivalence_established":False}
