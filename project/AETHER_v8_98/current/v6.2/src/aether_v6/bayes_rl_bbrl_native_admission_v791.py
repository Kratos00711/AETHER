"""Evidence gate and deterministic command plan for a future BBRL native build.

This module never executes CMake, a compiler, CTest, or source-controlled code.
It only admits a configure/build plan when independent source, audit, and
preflight evidence agree on one immutable source-tree fingerprint.
"""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path

EXCLUDED_DIRS = {".git", "build", "cmake-build-debug", "cmake-build-release", "__pycache__"}
SHA40 = re.compile(r"^[0-9a-f]{40}$")
SHA64 = re.compile(r"^[0-9a-f]{64}$")


def tree_digest(source_root: str | Path) -> dict:
    root = Path(source_root).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"source root is not a directory: {root}")
    h=hashlib.sha256(); count=0; total=0
    for p in sorted(root.rglob("*")):
        relpath=p.relative_to(root)
        if any(part in EXCLUDED_DIRS for part in relpath.parts):
            continue
        if p.is_symlink():
            raise ValueError(f"symlink in source tree is not admitted: {relpath.as_posix()}")
        if not p.is_file():
            continue
        rel=relpath.as_posix().encode("utf-8"); data=p.read_bytes()
        h.update(len(rel).to_bytes(8,"big")); h.update(rel)
        h.update(len(data).to_bytes(8,"big")); h.update(data)
        count+=1; total+=len(data)
    return {"file_count":count,"total_bytes":total,"sha256":h.hexdigest()}


def _load(path: str | Path, label: str) -> tuple[dict, list[str]]:
    p=Path(path)
    if not p.is_file(): return {}, [f"{label} report missing: {p}"]
    try: value=json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc: return {}, [f"{label} report invalid JSON: {type(exc).__name__}: {exc}"]
    if not isinstance(value,dict): return {}, [f"{label} report root must be an object"]
    return value, []


def evaluate_admission(source_root: str | Path, audit_report: str | Path,
                       build_report: str | Path, preflight_report: str | Path,
                       commit_sha: str, archive_sha256: str,
                       manual_review: dict | None = None,
                       build_dir: str | Path = "build/bbrl-native") -> dict:
    blockers=[]; warnings=[]
    if not SHA40.fullmatch(commit_sha or ""):
        blockers.append("A full 40-character lowercase upstream commit SHA is required")
    if not SHA64.fullmatch(archive_sha256 or ""):
        blockers.append("A verified 64-character source-archive SHA-256 is required")
    audit, errs=_load(audit_report,"source audit"); blockers.extend(errs)
    recon, errs=_load(build_report,"build reconnaissance"); blockers.extend(errs)
    pre, errs=_load(preflight_report,"toolchain preflight"); blockers.extend(errs)
    snapshot=None
    try: snapshot=tree_digest(source_root)
    except Exception as exc: blockers.append(f"source tree unavailable or unsafe: {type(exc).__name__}: {exc}")

    if audit:
        if audit.get("actual_upstream_source_available") is not True or audit.get("audit_executed_on_upstream_source") is not True:
            blockers.append("v7.88 lexical audit has not run on the actual upstream source")
    if recon:
        if recon.get("acquisition_succeeded") is not True or recon.get("source_archive_obtained") is not True:
            blockers.append("v7.89 build reconnaissance has no successfully acquired upstream archive")
        if recon.get("commit_sha_obtained") is not True:
            blockers.append("v7.89 did not obtain and record the pinned commit SHA")
        recorded=recon.get("commit_sha") or recon.get("resolved_commit_sha")
        if recorded and recorded != commit_sha:
            blockers.append("commit SHA differs between caller and build reconnaissance report")
    if pre:
        if pre.get("minimum_preflight",{}).get("ready_for_cmake_configure_attempt") is not True:
            blockers.append("v7.90 toolchain preflight is not ready")
        ps=pre.get("source_snapshot")
        if not isinstance(ps,dict) or not SHA64.fullmatch(str(ps.get("sha256",""))):
            blockers.append("v7.90 preflight contains no source-tree fingerprint")
        elif snapshot and ps.get("sha256") != snapshot["sha256"]:
            blockers.append("source tree fingerprint differs from v7.90 preflight snapshot")
    if snapshot and recon:
        rs=recon.get("source_tree_sha256") or recon.get("source_snapshot",{}).get("sha256") if isinstance(recon.get("source_snapshot"),dict) else recon.get("source_tree_sha256")
        if rs and rs != snapshot["sha256"]:
            blockers.append("source tree fingerprint differs from v7.89 reconnaissance")

    review={k:bool((manual_review or {}).get(k,False)) for k in (
        "license_reviewed","cmake_commands_reviewed","dependencies_reviewed","targets_reviewed")}
    for k,v in review.items():
        if not v: blockers.append(f"manual source review not attested: {k}")
    admitted=not blockers
    source=Path(source_root).resolve()
    bdir=Path(build_dir)
    plan={"configure_argv":["cmake","-S",str(source),"-B",str(bdir)],
          "build_argv":["cmake","--build",str(bdir),"--parallel","<N>"],
          "test_argv":["ctest","--test-dir",str(bdir),"--output-on-failure"],
          "commands_executed":False}
    return {"schema":"aether.bbrl.native_build_admission.v791",
            "admitted_for_manual_configure_review":admitted,
            "native_configure_executed":False,"native_build_executed":False,
            "native_tests_executed":False,"native_buildability_established":False,
            "native_algorithm_parity_established":False,
            "source_identity":{"repository":"https://github.com/mcastron/BBRL",
                               "commit_sha":commit_sha if SHA40.fullmatch(commit_sha or "") else None,
                               "archive_sha256":archive_sha256 if SHA64.fullmatch(archive_sha256 or "") else None,
                               "tree_snapshot":snapshot},
            "evidence_inputs":{"audit_report":str(audit_report),"build_report":str(build_report),
                               "preflight_report":str(preflight_report)},
            "manual_review_attestations":review,"blockers":blockers,"warnings":warnings,
            "command_plan":plan,
            "safety_contract":["No source-controlled code was executed.",
                "Admission requires the same source tree across audit and toolchain evidence.",
                "A plan is not a build; native parity requires method-specific conformance tests."]}


def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source-root",required=True); ap.add_argument("--audit-report",required=True)
    ap.add_argument("--build-report",required=True); ap.add_argument("--preflight-report",required=True)
    ap.add_argument("--commit-sha",required=True); ap.add_argument("--archive-sha256",required=True)
    ap.add_argument("--build-dir",default="build/bbrl-native"); ap.add_argument("--output",required=True)
    for name in ("license-reviewed","cmake-commands-reviewed","dependencies-reviewed","targets-reviewed"):
        ap.add_argument("--"+name,action="store_true")
    a=ap.parse_args()
    review={k.replace("-","_"):getattr(a,k.replace("-","_")) for k in
            ("license-reviewed","cmake-commands-reviewed","dependencies-reviewed","targets-reviewed")}
    report=evaluate_admission(a.source_root,a.audit_report,a.build_report,a.preflight_report,
                              a.commit_sha,a.archive_sha256,review,a.build_dir)
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"admitted":report["admitted_for_manual_configure_review"],
                      "blocker_count":len(report["blockers"]),"report":str(out)},indent=2))
    return 0 if report["admitted_for_manual_configure_review"] else 2
if __name__=="__main__": raise SystemExit(main())
