"""Create a hash-anchored lexical audit inventory for a local BBRL C++ snapshot.

This is deliberately not a C++ parser: findings are navigation evidence, not
proof of algorithmic semantics, buildability, or native parity.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path
from typing import Iterable

SOURCE_SUFFIXES = {".h", ".hh", ".hpp", ".hxx", ".c", ".cc", ".cpp", ".cxx"}
TARGETS = ("BFS3Agent", "SBOSSAgent", "BEBAgent", "BEB", "Offline")
OPTION_NAMES = ("--delta", "--C")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _mask_comments_and_literals(text: str) -> str:
    """Replace comments and quoted literals with spaces, preserving newlines."""
    out = list(text)
    i, n, state = 0, len(text), "code"
    while i < n:
        c = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if state == "code":
            if c == "/" and nxt == "/":
                out[i] = out[i + 1] = " " ; i += 2; state = "line"; continue
            if c == "/" and nxt == "*":
                out[i] = out[i + 1] = " " ; i += 2; state = "block"; continue
            if c == '"':
                out[i] = " "; i += 1; state = "string"; continue
            if c == "'":
                out[i] = " "; i += 1; state = "char"; continue
        elif state == "line":
            if c == "\n": state = "code"
            else: out[i] = " "
        elif state == "block":
            if c == "*" and nxt == "/":
                out[i] = out[i + 1] = " "; i += 2; state = "code"; continue
            if c != "\n": out[i] = " "
        elif state in ("string", "char"):
            quote = '"' if state == "string" else "'"
            if c == "\\":
                out[i] = " "
                if i + 1 < n and text[i + 1] != "\n": out[i + 1] = " "
                i += 2; continue
            if c == quote: state = "code"
            if c != "\n": out[i] = " "
        i += 1
    return "".join(out)


def _line_at(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def _brace_end(masked: str, open_pos: int) -> int | None:
    depth = 0
    for i in range(open_pos, len(masked)):
        if masked[i] == "{": depth += 1
        elif masked[i] == "}":
            depth -= 1
            if depth == 0: return i
    return None


def _context(lines: list[str], line: int, radius: int = 2) -> dict:
    lo, hi = max(1, line-radius), min(len(lines), line+radius)
    return {"start_line": lo, "end_line": hi,
            "text": "\n".join(f"{i}: {lines[i-1]}" for i in range(lo, hi+1))}


def audit_source_tree(source_root: str | Path, output_dir: str | Path) -> dict:
    root, out = Path(source_root).resolve(), Path(output_dir)
    if not root.is_dir(): raise FileNotFoundError(f"source root is not a directory: {root}")
    out.mkdir(parents=True, exist_ok=True)
    files, symbol_hits, option_hits, cmake_targets, license_files = [], [], [], [], []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        try: raw = path.read_bytes()
        except OSError: continue
        if path.name.lower().startswith(("license", "copying", "copyright")) or "license" in path.name.lower():
            license_files.append({"path": rel, "sha256": _sha(raw), "size_bytes": len(raw)})
        if path.suffix.lower() not in SOURCE_SUFFIXES and path.name.lower() not in {"cmakelists.txt"}:
            continue
        try: text = raw.decode("utf-8")
        except UnicodeDecodeError:
            files.append({"path": rel, "sha256": _sha(raw), "size_bytes": len(raw), "decode": "non-utf8"})
            continue
        lines = text.splitlines()
        masked = _mask_comments_and_literals(text)
        files.append({"path": rel, "sha256": _sha(raw), "size_bytes": len(raw), "line_count": len(lines)})
        if path.name.lower() == "cmakelists.txt":
            for m in re.finditer(r"\badd_(?:executable|library)\s*\(\s*([^\s)]+)", masked, re.I):
                cmake_targets.append({"path": rel, "line": _line_at(masked, m.start()), "target": m.group(1)})
        for target in TARGETS:
            pattern = re.compile(rf"\b(?:class|struct)\s+{re.escape(target)}\b")
            for m in pattern.finditer(masked):
                line = _line_at(masked, m.start())
                brace = masked.find("{", m.end())
                semi = masked.find(";", m.end())
                if brace >= 0 and (semi < 0 or brace < semi):
                    end = _brace_end(masked, brace)
                else:
                    end = None
                symbol_hits.append({"kind": "class_or_struct_declaration", "symbol": target,
                    "path": rel, "line": line,
                    "end_line": _line_at(masked, end) if end is not None else None,
                    "sha256": _sha(raw), "context": _context(lines, line)})
        # Option spellings often live in string literals, so search comment-masked raw text.
        no_comments = _mask_comments_only(text)
        for option in OPTION_NAMES:
            for m in re.finditer(re.escape(option), no_comments):
                line = _line_at(no_comments, m.start())
                option_hits.append({"option": option, "path": rel, "line": line,
                    "sha256": _sha(raw), "context": _context(lines, line)})
    report = {
        "schema": "aether.bbrl.source_lexical_audit.v788",
        "source_root_label": root.name,
        "source_root_absolute_path_recorded": False,
        "file_count": len(files), "source_file_count": sum(1 for f in files if "line_count" in f),
        "files": files, "cmake_targets": cmake_targets,
        "symbol_hits": symbol_hits, "option_hits": option_hits,
        "license_files": license_files,
        "interpretation": {
            "status": "lexical_inventory_only",
            "cpp_parser_used": False,
            "claims_native_buildability": False,
            "claims_algorithmic_semantics": False,
            "claims_native_parity": False,
            "limitations": ["C++ templates, macros, generated code and overload resolution are not semantically parsed.",
                "Symbol hits identify declarations, not necessarily complete implementations.",
                "Option hits may be help text or tests rather than active parser bindings.",
                "CMake target extraction is a simple lexical scan.",
                "A human must inspect hash-anchored source ranges and build/test the pinned revision."]
        }
    }
    (out / "AETHER_BBRL_SOURCE_LEXICAL_AUDIT_v788.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    md = ["# BBRL source lexical audit (v7.88)", "", f"- Files inventoried: {len(files)}", f"- Source files decoded: {report['source_file_count']}",
          f"- CMake targets: {len(cmake_targets)}", f"- Class/struct hits: {len(symbol_hits)}", f"- `--delta` / `--C` hits: {len(option_hits)}", f"- License-like files: {len(license_files)}", "",
          "> **Scope:** lexical navigation evidence only. This report does not establish C++ semantics, successful compilation, canonical algorithm fidelity, or native parity.", "", "## Symbol declarations", ""]
    md += [f"- `{h['symbol']}` — `{h['path']}:{h['line']}` (end line: {h['end_line']}; SHA-256 `{h['sha256']}`)" for h in symbol_hits] or ["- No declarations found."]
    md += ["", "## CLI option occurrences", ""]
    md += [f"- `{h['option']}` — `{h['path']}:{h['line']}` (SHA-256 `{h['sha256']}`)" for h in option_hits] or ["- No occurrences found."]
    md += ["", "## CMake targets", ""]
    md += [f"- `{h['target']}` — `{h['path']}:{h['line']}`" for h in cmake_targets] or ["- No targets found."]
    md += ["", "## Limitations", ""] + [f"- {x}" for x in report["interpretation"]["limitations"]] + [""]
    (out / "AETHER_BBRL_SOURCE_LEXICAL_AUDIT_v788.md").write_text("\n".join(md), encoding="utf-8")
    return report


def _mask_comments_only(text: str) -> str:
    """Mask comments but preserve quoted literals for CLI flag discovery."""
    out=list(text); i=0; state="code"; n=len(text)
    while i<n:
        c=text[i]; nxt=text[i+1] if i+1<n else ""
        if state=="code":
            if c=="/" and nxt=="/": out[i]=out[i+1]=" "; i+=2; state="line"; continue
            if c=="/" and nxt=="*": out[i]=out[i+1]=" "; i+=2; state="block"; continue
            if c=='"': state="string"
            elif c=="'": state="char"
        elif state=="line":
            if c=="\n": state="code"
            else: out[i]=" "
        elif state=="block":
            if c=="*" and nxt=="/": out[i]=out[i+1]=" "; i+=2; state="code"; continue
            if c!="\n": out[i]=" "
        elif state in ("string","char"):
            q='"' if state=="string" else "'"
            if c=="\\": i+=2; continue
            if c==q: state="code"
        i+=1
    return "".join(out)
