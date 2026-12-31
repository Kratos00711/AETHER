"""Conservative lexical C++ interface checks; fixture evidence is never upstream evidence."""
from pathlib import Path
import re
REQUIRED_SYMBOLS={"beb":[r"\bBEB\b",r"bonus"],"sboss":[r"\bSBOSS\b",r"sample"],"bfs3":[r"\bBFS3\b",r"FSSS"]}
def inspect_cpp_tree(source_root):
 root=Path(source_root); files=sorted([*root.rglob("*.h"),*root.rglob("*.hpp"),*root.rglob("*.cc"),*root.rglob("*.cpp")]) if root.is_dir() else []
 text="\n".join(p.read_text(encoding="utf-8",errors="replace") for p in files)
 checks={k:{"patterns":v,"matched":all(re.search(x,text,re.I) for x in v)} for k,v in REQUIRED_SYMBOLS.items()}
 cli={"delta_option":bool(re.search(r"--delta|delta",text,re.I)),"C_option":bool(re.search(r"--C|\bC\b",text))}
 cmake=(root/"CMakeLists.txt").read_text(encoding="utf-8",errors="replace") if (root/"CMakeLists.txt").is_file() else ""
 return {"schema":"aether.bbrl.cpp_lexical_conformance.v796","source_root":str(root),"cpp_files_scanned":len(files),"checks":checks,"cli_surface":cli,"cmake_present":bool(cmake),"fixture_only":False,"upstream_source_verified":False,"parity_established":False,"status":"no_source" if not files else ("lexical_candidates_found" if all(x["matched"] for x in checks.values()) else "incomplete"),"limitations":["lexical matches do not prove signatures, semantics, compilation, or runtime behavior","only a verified upstream snapshot may be labelled upstream evidence"]}
def validate_fixture_contract(report):
 if report.get("upstream_source_verified") or report.get("parity_established"): raise ValueError("fixture validator cannot certify upstream or parity")
 return True
