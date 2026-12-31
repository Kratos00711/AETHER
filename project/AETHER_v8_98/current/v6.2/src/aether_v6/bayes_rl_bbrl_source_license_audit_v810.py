"""Commit-pinned BBRL source, license-text and CMake inventory audit (v8.10).

Lexical/build-graph reconnaissance only: no full C++ parsing, legal advice,
buildability claim, or algorithmic-equivalence claim is made.
"""
from __future__ import annotations
import hashlib, json, re
from pathlib import Path

SCHEMA="aether.bbrl.source_license_build_audit.v810"
CPP_SUFFIXES={".h",".hh",".hpp",".hxx",".c",".cc",".cpp",".cxx"}
GPL_MARKERS=("GNU GENERAL PUBLIC LICENSE","Version 2, June 1991")
AGENT_SYMBOLS=("BFS3Agent","SBOSSAgent","BEBAgent")

def _sha(data:bytes)->str:
    return hashlib.sha256(data).hexdigest()

def _extract_calls(text:str,name:str)->list[str]:
    pattern=re.compile(r"\b"+re.escape(name)+r"\s*\((.*?)\)",re.I|re.S)
    return [re.sub(r"\s+"," ",m.group(1)).strip() for m in pattern.finditer(text)]

def audit_bbrl_source_v810(source_root:str|Path|None)->dict:
    if source_root is None or not Path(source_root).is_dir():
        return {"schema":SCHEMA,"status":"no_source_snapshot","source_snapshot_verified":False,
            "license_text_verified":False,"cmake_graph_available":False,"cpp_file_count":0,
            "agent_symbol_hits":{x:[] for x in AGENT_SYMBOLS},
            "claims":{"gpl_compliance_determined":False,"native_buildability":False,"algorithm_parity":False}}
    root=Path(source_root).resolve()
    manifest_path=root/"AETHER_BBRL_SOURCE_INGEST_MANIFEST_v786.json"
    try: manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError): manifest={}
    pinned=bool(re.fullmatch(r"[0-9a-f]{40}",str(manifest.get("commit_sha",""))))
    cpp_files=[]; hits={x:[] for x in AGENT_SYMBOLS}; cmake_files=[]; targets=[]; links=[]; subdirs=[]; licenses=[]
    for path in sorted(x for x in root.rglob("*") if x.is_file()):
        rel=path.relative_to(root).as_posix(); raw=path.read_bytes(); digest=_sha(raw)
        if "license" in path.name.lower() or path.name.lower() in {"copying","copyright"}:
            txt=raw.decode("utf-8",errors="replace")
            licenses.append({"path":rel,"sha256":digest,"size_bytes":len(raw),
                "gpl_v2_text_markers_present":all(m.lower() in txt.lower() for m in GPL_MARKERS)})
        if path.suffix.lower() in CPP_SUFFIXES:
            txt=raw.decode("utf-8",errors="replace")
            cpp_files.append({"path":rel,"sha256":digest,"size_bytes":len(raw)})
            for symbol in AGENT_SYMBOLS:
                if re.search(r"\b(?:class|struct)\s+"+re.escape(symbol)+r"\b",txt):
                    hits[symbol].append(rel)
        if path.name.lower()=="cmakelists.txt":
            txt=raw.decode("utf-8",errors="replace")
            cmake_files.append({"path":rel,"sha256":digest})
            for target in _extract_calls(txt,"add_executable")+_extract_calls(txt,"add_library"):
                targets.append({"path":rel,"declaration":target})
            for item in _extract_calls(txt,"target_link_libraries"):
                links.append({"path":rel,"declaration":item})
            for item in _extract_calls(txt,"add_subdirectory"):
                subdirs.append({"path":rel,"declaration":item})
    license_verified=any(x["gpl_v2_text_markers_present"] for x in licenses)
    checklist={
        "preserve_copyright_and_license_notices":True,
        "provide_corresponding_source_when_distribution_requires_it":True,
        "mark_modified_files_and_dates_when_distributing_modified_versions":True,
        "retain_license_and_warranty_disclaimer":True,
        "review_separate_library_or_dependency_licenses":True,
        "legal_review_required_before_redistribution":True,
        "basis":"GPL-2.0 repository metadata; exact included license text must be checked",
        "legal_advice":False,
    }
    return {"schema":SCHEMA,"status":"source_audited" if pinned else "snapshot_not_commit_pinned",
        "source_root_label":root.name,"source_snapshot_verified":pinned,
        "source_commit":manifest.get("commit_sha") if pinned else None,
        "source_archive_sha256":manifest.get("archive_sha256") if pinned else None,
        "cpp_file_count":len(cpp_files),"cpp_files":cpp_files,"agent_symbol_hits":hits,
        "all_three_agent_classes_found":all(hits.values()),"cmake_graph_available":bool(cmake_files),
        "cmake_files":cmake_files,"cmake_targets":targets,"target_link_libraries":links,
        "subdirectories":subdirs,"license_files":licenses,"license_text_verified":license_verified,
        "license_obligations_checklist":checklist,
        "claims":{"gpl_compliance_determined":False,"native_buildability":False,"algorithm_parity":False},
        "limitations":["lexical class and CMake scans are navigation evidence, not full language parsing",
          "a GPL-2.0 label is not a substitute for reviewing the exact license file and distribution context",
          "source inventory does not establish algorithm semantics or parity"]}

def write_audit(report:dict,output_path:str|Path)->None:
    Path(output_path).write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
