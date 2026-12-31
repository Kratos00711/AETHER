#!/usr/bin/env python3
"""Parse BBRL IExperiment/Experiment serialized text outputs (v8.94 audit subset)."""
from pathlib import Path

def parse_experiment(path):
    data = Path(path).read_bytes(); pos = 0
    def line():
        nonlocal pos
        end = data.find(b"\n", pos)
        if end < 0: raise ValueError("unexpected EOF while reading line")
        value = data[pos:end].decode("utf-8"); pos = end + 1; return value
    def skip_block(n):
        nonlocal pos
        if n < 0 or pos+n > len(data): raise ValueError("invalid serialized block length")
        block=data[pos:pos+n]; pos += n
        if pos < len(data) and data[pos:pos+1] == b"\n": pos += 1
        return block
    if line() != "Serializable": raise ValueError("not a BBRL Serializable stream")
    serial_version=int(line())
    if line() != "IExperiment": raise ValueError("missing IExperiment base record")
    int(line()); name=line(); mdp_count=int(line())
    for _ in range(mdp_count): skip_block(int(line()))
    simulations_per_mdp=int(line()); elapsed_seconds=float(line()); save_trajectories=bool(int(line()))
    sim_record_count=int(line())
    for _ in range(sim_record_count):
        length=int(line())
        if length: skip_block(length)
    rlist_count=int(line()); reward_lengths=[]; reward_vectors=[]
    for _ in range(rlist_count):
        count=int(line()); reward_lengths.append(count); reward_vectors.append([float(line()) for __ in range(count)])
    next_mdp=int(line())
    if line() != "Experiment": raise ValueError("missing Experiment derived record")
    int(line()); gamma=float(line()); horizon=int(line()); safe_simulations=bool(int(line()))
    return {"serial_version":serial_version,"name":name,"mdp_count":mdp_count,"simulations_per_mdp":simulations_per_mdp,"elapsed_seconds":elapsed_seconds,"save_trajectories":save_trajectories,"sim_record_count":sim_record_count,"rlist_count":rlist_count,"reward_lengths":reward_lengths,"reward_vectors":reward_vectors,"next_mdp":next_mdp,"gamma":gamma,"horizon":horizon,"safe_simulations":safe_simulations,"trailing_bytes":len(data)-pos}
