"""Build-admission contract grounded in the BBRL Developer Guide (v8.16).

It separates documented build modes from local toolchain observations and
requires a verified source snapshot before any build can be admitted.
"""
from __future__ import annotations
import shutil,platform
SCHEMA="aether.bbrl.build_admission.v816"
PROFILES={
 "debug":{"compile_flags":["-O0","-g","-Wall","-W","-Wextra","-Wno-long-long","-pedantic-errors"],"defines":[],"intent":"debugging and integrity checks"},
 "valgrind":{"compile_flags":["-O0","-g"],"defines":[],"intent":"Valgrind instrumentation profile"},
 "gprof":{"compile_flags":["-O0","-pg"],"defines":["-DNDEBUG"],"intent":"gprof profiling profile"},
 "release":{"compile_flags":["-g","-O3","-fPIC"],"defines":["-DNDEBUG"],"intent":"release profile"},
}
def assess_build_admission(*,source_audit:dict|None,profile:str="debug",tool_lookup=shutil.which)->dict:
    if profile not in PROFILES: raise ValueError("profile must be one of: "+", ".join(PROFILES))
    tools={name:tool_lookup(name) for name in ("cmake","c++","g++","make","ninja")}
    blockers=[]
    if not isinstance(source_audit,dict) or source_audit.get("source_snapshot_verified") is not True: blockers.append("commit-pinned source snapshot not verified")
    if not isinstance(source_audit,dict) or source_audit.get("cmake_graph_available") is not True: blockers.append("source CMake graph not inspected")
    if not isinstance(source_audit,dict) or source_audit.get("license_text_verified") is not True: blockers.append("exact upstream license text not verified")
    if not tools.get("cmake"): blockers.append("cmake executable unavailable")
    if not (tools.get("c++") or tools.get("g++")): blockers.append("C++ compiler unavailable")
    return {"schema":SCHEMA,"status":"blocked" if blockers else "eligible_for_manual_build_review","profile":profile,
      "documented_profile":PROFILES[profile],"local_toolchain_presence":tools,"platform":platform.platform(),
      "dds_initialization_requirement":"call dds::init() before any dds namespace class or method",
      "documented_custom_target":"BBRL-custom is built from src/custom.cpp when compiling BBRL",
      "source_snapshot_verified":bool(isinstance(source_audit,dict) and source_audit.get("source_snapshot_verified") is True),
      "blockers":blockers,"build_command_emitted":False,"build_performed":False,"binary_executed":False,
      "claims":{"native_buildability":False,"native_execution":False,"algorithm_parity":False},
      "developer_guide_warning":"debug, Valgrind, gprof and release modes are alternatives; do not activate several modes simultaneously"}
