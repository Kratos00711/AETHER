import hashlib, os, stat, tempfile
from pathlib import Path
import pytest
from aether_v6.bayes_rl_bbrl_native_exec_v798 import run_native, sha256_file

def executable(tmp_path, body):
 p=tmp_path/"fake-native"; p.write_text("#!/usr/bin/env python3\n"+body); p.chmod(0o755); return p

def test_default_is_plan_only(tmp_path):
 r=run_native(tmp_path/"missing",{},expected_sha256="0"*64)
 assert r["status"]=="plan_only" and not r["executed"]

def test_requires_both_acknowledgements(tmp_path):
 p=executable(tmp_path,"print('{}')")
 r=run_native(p,{},expected_sha256=sha256_file(p),execute=True)
 assert r["status"]=="plan_only" and not r["executed"]

def test_digest_pinned_json_roundtrip(tmp_path):
 p=executable(tmp_path,"import sys,json; x=json.load(sys.stdin); print(json.dumps({'echo':x['case_id']}))")
 r=run_native(p,{"case_id":"c1"},expected_sha256=sha256_file(p),execute=True,allow_native_execution=True)
 assert r["result"]=={"echo":"c1"} and not r["native_parity_established"]

def test_digest_mismatch_refused(tmp_path):
 p=executable(tmp_path,"print('{}')")
 with pytest.raises(ValueError,match="digest mismatch"):
  run_native(p,{},expected_sha256="0"*64,execute=True,allow_native_execution=True)

def test_timeout_bounded(tmp_path):
 p=executable(tmp_path,"import time; time.sleep(2)")
 with pytest.raises(Exception):
  run_native(p,{},expected_sha256=sha256_file(p),execute=True,allow_native_execution=True,timeout_seconds=.05)

def test_invalid_digest_and_payload(tmp_path):
 p=executable(tmp_path,"print('{}')")
 with pytest.raises(ValueError): run_native(p,{},expected_sha256="A"*64,execute=True,allow_native_execution=True)
 with pytest.raises(TypeError): run_native(p,[],expected_sha256=sha256_file(p),execute=True,allow_native_execution=True)

def test_nonzero_exit_refused(tmp_path):
 p=executable(tmp_path,"raise SystemExit(4)")
 with pytest.raises(RuntimeError,match="status 4"):
  run_native(p,{},expected_sha256=sha256_file(p),execute=True,allow_native_execution=True)

def test_invalid_json_refused(tmp_path):
 p=executable(tmp_path,"print('not-json')")
 with pytest.raises(ValueError,match="valid UTF-8 JSON"):
  run_native(p,{},expected_sha256=sha256_file(p),execute=True,allow_native_execution=True)

def test_output_limit_refused(tmp_path):
 p=executable(tmp_path,"print('x'*1000)")
 with pytest.raises(ValueError,match="output exceeded"):
  run_native(p,{},expected_sha256=sha256_file(p),execute=True,allow_native_execution=True,max_output_bytes=100)
