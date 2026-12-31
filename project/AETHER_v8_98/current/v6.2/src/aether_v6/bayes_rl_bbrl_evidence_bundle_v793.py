"""Cross-check BBRL acquisition/audit/recon/preflight/admission evidence (v7.93)."""
from __future__ import annotations
import hashlib, json, re
from pathlib import Path
SHA40=re.compile(r"^[0-9a-f]{40}$"); SHA64=re.compile(r"^[0-9a-f]{64}$")

def load(path):
    p=Path(path)
    if not p.is_file(): return None, f"missing: {p}"
    try: v=json.loads(p.read_text(encoding="utf-8"))
    except Exception as e: return None, f"invalid JSON: {p}: {type(e).__name__}"
    return (v,None) if isinstance(v,dict) else (None,f"root is not an object: {p}")

def validate_evidence_bundle(paths: dict) -> dict:
    required=("acquisition","ingestion","audit","recon","preflight","admission")
    reports={}; blockers=[]
    for key in required:
        if key not in paths: blockers.append(f"evidence path not supplied: {key}"); continue
        obj,err=load(paths[key]);
        if err: blockers.append(f"{key}: {err}")
        else: reports[key]=obj
    acq=reports.get("acquisition",{}); ing=reports.get("ingestion",{}); audit=reports.get("audit",{})
    recon=reports.get("recon",{}); pre=reports.get("preflight",{}); adm=reports.get("admission",{})
    sha=acq.get("resolved_commit_sha") or acq.get("commit_sha")
    archive=acq.get("archive_sha256")
    if not isinstance(sha,str) or not SHA40.fullmatch(sha): blockers.append("acquisition has no full lowercase commit SHA")
    if not isinstance(archive,str) or not SHA64.fullmatch(archive): blockers.append("acquisition has no archive SHA-256")
    im_sha=ing.get("commit_sha") or ing.get("source_commit_sha")
    if im_sha and sha and im_sha != sha: blockers.append("ingestion commit SHA differs from acquisition")
    for name,obj in (("audit",audit),("recon",recon),("preflight",pre),("admission",adm)):
        declared=obj.get("commit_sha") or obj.get("resolved_commit_sha")
        if declared and sha and declared != sha: blockers.append(f"{name} commit SHA differs from acquisition")
    if audit and audit.get("audit_executed_on_upstream_source") is not True: blockers.append("audit is not proven to have run on upstream source")
    if recon and recon.get("acquisition_succeeded") is not True: blockers.append("build reconnaissance does not confirm acquisition")
    ps=pre.get("source_snapshot") if isinstance(pre.get("source_snapshot"),dict) else {}
    rs=recon.get("source_snapshot") if isinstance(recon.get("source_snapshot"),dict) else {}
    ds=adm.get("source_identity",{}).get("tree_snapshot",{}) if isinstance(adm.get("source_identity"),dict) else {}
    if not isinstance(ds,dict): ds={}
    fingerprints=[x.get("sha256") for x in (ps,rs,ds) if x.get("sha256")]
    if fingerprints and len(set(fingerprints)) != 1: blockers.append("source-tree fingerprints disagree across evidence")
    if adm.get("admitted_for_manual_configure_review") is not True: blockers.append("native build admission is not granted")
    return {"schema":"aether.bbrl.evidence_bundle_validation.v793", "valid":not blockers,
            "commit_sha":sha if isinstance(sha,str) and SHA40.fullmatch(sha) else None,
            "archive_sha256":archive if isinstance(archive,str) and SHA64.fullmatch(archive) else None,
            "source_tree_fingerprints":fingerprints, "reports_loaded":sorted(reports),
            "blockers":blockers, "native_build_executed":False, "native_parity_established":False}
