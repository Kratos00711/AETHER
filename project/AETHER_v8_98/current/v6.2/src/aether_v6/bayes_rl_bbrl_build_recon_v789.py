"""Offline build-system reconnaissance for a local BBRL source snapshot.

This inventory is preparatory evidence only. It does not execute CMake,
compile C++, resolve dependencies, or establish native algorithm parity.
"""
from __future__ import annotations
import hashlib, json, re
from pathlib import Path

BUILD_FILES = {
    "cmake": {"CMakeLists.txt", "CMakePresets.json", "CMakeUserPresets.json"},
    "make": {"Makefile", "GNUmakefile"},
    "meson": {"meson.build", "meson_options.txt"},
    "bazel": {"WORKSPACE", "WORKSPACE.bazel", "BUILD", "BUILD.bazel"},
    "qmake": {".pro"},
}
PATTERNS = {
    "find_package": re.compile(r"\bfind_package\s*\(\s*([^\s)]+)", re.I),
    "pkg_check_modules": re.compile(r"\bpkg_check_modules\s*\(\s*([^\s)]+)", re.I),
    "target_link_libraries": re.compile(r"\btarget_link_libraries\s*\(\s*([^\s)]+)", re.I),
    "add_subdirectory": re.compile(r"\badd_subdirectory\s*\(\s*([^\s)]+)", re.I),
    "include_directories": re.compile(r"\binclude_directories\s*\(([^)]*)\)", re.I | re.S),
}

def _sha(b: bytes) -> str: return hashlib.sha256(b).hexdigest()

def _mask(text: str) -> str:
    # Conservative CMake comment masker; quoted arguments are retained.
    out=[]; quoted=False; escaped=False
    for line in text.splitlines(keepends=True):
        buf=[]; i=0
        while i<len(line):
            c=line[i]
            if escaped: buf.append(c); escaped=False; i+=1; continue
            if quoted and c=='\\': buf.append(c); escaped=True; i+=1; continue
            if c=='"': quoted=not quoted; buf.append(c); i+=1; continue
            if c=='#' and not quoted:
                buf.extend('\n' if x=='\n' else ' ' for x in line[i:]); break
            buf.append(c); i+=1
        out.extend(buf)
    return ''.join(out)

def audit_build_system(source_root: str | Path, output_dir: str | Path) -> dict:
    root=Path(source_root).resolve(); out=Path(output_dir)
    if not root.is_dir(): raise FileNotFoundError(f"source root is not a directory: {root}")
    out.mkdir(parents=True, exist_ok=True)
    build_files=[]; references=[]; ci_files=[]; submodules=[]
    for p in sorted(x for x in root.rglob('*') if x.is_file()):
        rel=p.relative_to(root).as_posix(); name=p.name
        try: raw=p.read_bytes()
        except OSError: continue
        digest=_sha(raw)
        if name in {".gitmodules"}:
            submodules.append({"path":rel,"sha256":digest,"size_bytes":len(raw)})
        if rel.startswith((".github/workflows/", ".gitlab/", ".circleci/")) or name in {"Jenkinsfile", ".travis.yml"}:
            ci_files.append({"path":rel,"sha256":digest,"size_bytes":len(raw)})
        kind=next((k for k,names in BUILD_FILES.items() if name in names or (k=="qmake" and p.suffix==".pro")),None)
        if not kind: continue
        try: text=raw.decode('utf-8')
        except UnicodeDecodeError:
            build_files.append({"path":rel,"kind":kind,"sha256":digest,"decode":"non-utf8"}); continue
        build_files.append({"path":rel,"kind":kind,"sha256":digest,"size_bytes":len(raw),"line_count":len(text.splitlines())})
        if kind=="cmake":
            masked=_mask(text)
            for label,pat in PATTERNS.items():
                for m in pat.finditer(masked):
                    line=masked.count('\n',0,m.start())+1
                    value=' '.join(m.group(1).split())[:240]
                    references.append({"kind":label,"value":value,"path":rel,"line":line,"sha256":digest})
    counts={k:sum(1 for x in build_files if x['kind']==k) for k in sorted(BUILD_FILES)}
    report={"schema":"aether.bbrl.build_recon.v789","source_root_label":root.name,
      "source_root_absolute_path_recorded":False,"build_file_count":len(build_files),"build_system_counts":counts,
      "build_files":build_files,"cmake_dependency_and_target_references":references,
      "ci_configuration_files":ci_files,"git_submodule_metadata":submodules,
      "interpretation":{"status":"offline_build_reconnaissance_only","cmake_executed":False,"compiler_invoked":False,
       "dependencies_resolved":False,"native_buildability_established":False,"native_semantic_parity_established":False,
       "limitations":["CMake references are lexical and may include inactive conditional branches.",
        "Dependency names are not proof that packages are installed or versions are compatible.",
        "CI files and submodule metadata are inventoried but not executed or fetched.",
        "A successful native build and method-specific conformance tests remain required."]}}
    (out/'AETHER_BBRL_BUILD_RECON_v789.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    lines=["# BBRL build-system reconnaissance (v7.89)","",f"- Build metadata files: {len(build_files)}",f"- CI configuration files: {len(ci_files)}",f"- Git submodule metadata files: {len(submodules)}","","> **Scope:** static inventory only. No build was configured or executed.","","## Build systems",""]
    lines += [f"- {k}: {v}" for k,v in counts.items()]
    lines += ["","## CMake references",""]
    lines += [f"- `{x['kind']}` `{x['value']}` — `{x['path']}:{x['line']}` (SHA-256 `{x['sha256']}`)" for x in references] or ["- No CMake references found."]
    lines += ["","## CI configuration",""]+[f"- `{x['path']}` (SHA-256 `{x['sha256']}`)" for x in ci_files]
    lines += ["","## Submodule metadata",""]+[f"- `{x['path']}` (SHA-256 `{x['sha256']}`)" for x in submodules]
    lines += ["","## Required next actions","","1. Inspect pinned CMake configuration and toolchain requirements.","2. Resolve and record exact dependency versions.","3. Configure and build in a clean, logged environment.","4. Run native parser regression and algorithm-specific conformance tests.","5. Preserve compiler, dependency, build-log and test-result hashes.",""]
    (out/'AETHER_BBRL_BUILD_RECON_v789.md').write_text('\n'.join(lines),encoding='utf-8')
    return report
