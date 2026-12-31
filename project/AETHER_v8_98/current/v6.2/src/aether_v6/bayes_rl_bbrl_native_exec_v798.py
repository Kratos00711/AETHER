"""Opt-in, digest-pinned native adapter. No upstream code is built or run by default."""
from __future__ import annotations
import hashlib, json, os, stat, subprocess, tempfile
from pathlib import Path

SCHEMA = "aether.bbrl.native_execution.v798"

def sha256_file(path: str | Path) -> str:
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def run_native(binary: str | Path, payload: dict, *, expected_sha256: str,
               execute: bool=False, allow_native_execution: bool=False,
               timeout_seconds: float=30.0, max_output_bytes: int=2_000_000) -> dict:
    """Send one JSON object on stdin; require one JSON object on stdout.

    This adapter does not build binaries. The caller must supply a separately
    admitted binary and its independently recorded SHA-256.
    """
    path=Path(binary)
    if not execute or not allow_native_execution:
        return {"schema":SCHEMA,"status":"plan_only","executed":False}
    if timeout_seconds<=0 or timeout_seconds>300: raise ValueError("timeout_seconds must be in (0, 300]")
    if max_output_bytes<1 or max_output_bytes>20_000_000: raise ValueError("invalid max_output_bytes")
    if not path.is_file(): raise FileNotFoundError(path)
    mode=path.stat().st_mode
    if not (mode & (stat.S_IXUSR|stat.S_IXGRP|stat.S_IXOTH)): raise PermissionError("native binary is not executable")
    if len(expected_sha256)!=64 or any(c not in "0123456789abcdef" for c in expected_sha256):
        raise ValueError("expected_sha256 must be lowercase SHA-256")
    actual=sha256_file(path)
    if actual!=expected_sha256: raise ValueError("native binary digest mismatch")
    if not isinstance(payload,dict): raise TypeError("payload must be a JSON object")
    encoded=json.dumps(payload,separators=(",",":"),allow_nan=False).encode()
    with tempfile.TemporaryFile() as stdout_file, tempfile.TemporaryFile() as stderr_file:
        proc=subprocess.run([str(path.resolve()),"--aether-json-stdin"],input=encoded,
            stdout=stdout_file,stderr=stderr_file,timeout=timeout_seconds,
            check=False,shell=False,env={"PATH":os.environ.get("PATH","")})
        stdout_size=stdout_file.tell(); stderr_size=stderr_file.tell()
        if stdout_size>max_output_bytes or stderr_size>max_output_bytes:
            raise ValueError("native process output exceeded configured limit")
        if proc.returncode!=0: raise RuntimeError(f"native process exited with status {proc.returncode}")
        stdout_file.seek(0); stdout=stdout_file.read()
    try: result=json.loads(stdout.decode("utf-8"))
    except Exception as e: raise ValueError("native stdout was not valid UTF-8 JSON") from e
    if not isinstance(result,dict): raise ValueError("native result must be a JSON object")
    return {"schema":SCHEMA,"status":"executed_unverified","executed":True,
            "binary_sha256":actual,"returncode":proc.returncode,"result":result,
            "native_parity_established":False}
