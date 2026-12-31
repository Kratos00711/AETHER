"""Fail-closed validation helpers for native BFS3 smoke evidence (v9.03)."""
from __future__ import annotations
import hashlib, json, subprocess, time
from pathlib import Path
from typing import Sequence
from aether_v6 import bbrl_protocol_v901 as protocol
from aether_v6 import bbrl_budget_pipeline_v900 as budget
from tools.parse_bbrl_result_v894 import parse_experiment

SCHEMA = "aether.bbrl_native_bfs3_smoke.v903"
CLASSIFICATION = "NATIVE_SINGLE_CONDITION_PLUMBING_SMOKE_ONLY"

def sha256_file(path: str | Path) -> str:
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024), b""): h.update(block)
    return h.hexdigest()

def validate_bfs3_result(path: str | Path, *, mdp_count: int, reward_length: int, gamma: float, horizon: int, safe_simulations: bool=True) -> dict:
    p=Path(path)
    if not p.is_file() or p.stat().st_size == 0: raise ValueError("result file missing or empty")
    parsed=parse_experiment(p)
    checks={
      "mdp_count": parsed["mdp_count"] == mdp_count,
      "reward_vector_count": parsed["rlist_count"] == mdp_count,
      "next_mdp": parsed["next_mdp"] == mdp_count,
      "reward_lengths": len(parsed["reward_lengths"]) == mdp_count and all(x == reward_length for x in parsed["reward_lengths"]),
      "reward_vectors": len(parsed["reward_vectors"]) == mdp_count and all(len(x)==reward_length for x in parsed["reward_vectors"]),
      "gamma": abs(parsed["gamma"]-gamma) < 1e-12,
      "horizon": parsed["horizon"] == horizon,
      "safe_simulations": parsed["safe_simulations"] is safe_simulations,
      "trailing_bytes": parsed["trailing_bytes"] == 0,
    }
    return {"parsed":parsed, "checks":checks, "admitted":all(checks.values()), "result_sha256":sha256_file(p), "result_bytes":p.stat().st_size}

def build_bfs3_commands(*, dds_binary, zlib_binary, distribution, experiment, agent_file, result_file, offline_seed, run_seed, k=1, c=2, d=15, threads=1):
    params={"K":k,"C":c,"D":d}
    offline=protocol.build_offline_argv(dds_binary,seed=offline_seed,agent="BFS3Agent",params=params,distribution=distribution,output=agent_file)
    decompress_agent=protocol.build_decompress_argv(zlib_binary,str(agent_file)+".zz")
    run=protocol.build_experiment_argv(dds_binary,seed=run_seed,experiment_file=experiment,agent="BFS3Agent",agent_file=agent_file,params=params,output=result_file,threads=threads)
    decompress_result=protocol.build_decompress_argv(zlib_binary,str(result_file)+".zz")
    return {"offline_agent_creation":offline,"agent_decompression":decompress_agent,"experiment_execution":run,"result_decompression":decompress_result}

def run_native_bfs3_smoke(*, commands: dict, cwd: str | Path, log_dir: str | Path, timeout_seconds: float=120.0) -> dict:
    """Execute four declared stages sequentially; reject on any failure/timeout."""
    cwd=Path(cwd).resolve(); log_dir=Path(log_dir); log_dir.mkdir(parents=True,exist_ok=True)
    records=[]; admitted=True; start=time.monotonic()
    for i,(stage,argv) in enumerate(commands.items()):
        out=log_dir/f"{i:02d}_{stage}.stdout"; err=log_dir/f"{i:02d}_{stage}.stderr"
        t0=time.monotonic()
        try:
            with out.open("wb") as fo, err.open("wb") as fe:
                cp=subprocess.run(argv,cwd=cwd,stdout=fo,stderr=fe,timeout=timeout_seconds,check=False)
            code=cp.returncode; timed_out=False
        except subprocess.TimeoutExpired:
            code=None; timed_out=True
        rec={"stage":stage,"argv":list(argv),"exit_code":code,"timed_out":timed_out,"elapsed_seconds":round(time.monotonic()-t0,6),"stdout":str(out),"stderr":str(err),"stdout_sha256":sha256_file(out),"stderr_sha256":sha256_file(err)}
        records.append(rec)
        if code != 0 or timed_out: admitted=False; break
    return {"schema":SCHEMA,"classification":CLASSIFICATION,"admitted":admitted and len(records)==len(commands),"elapsed_wall_seconds":round(time.monotonic()-start,6),"stages":records}
