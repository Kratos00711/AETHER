import json, sys
from pathlib import Path
import pytest
from aether_v6.bbrl_native_smoke_v903 import validate_bfs3_result, build_bfs3_commands, sha256_file

def fixture_result(tmp_path):
    # Minimal valid BBRL serialized stream: zero-byte MDP blocks and two reward vectors.
    p=tmp_path/"result.dat"
    p.write_text("Serializable\n0\nIExperiment\n0\nfixture\n2\n0\n0\n1\n1.5\n0\n0\n2\n2\n1.0\n2.0\n2\n3.0\n4.0\n2\nExperiment\n0\n0.95\n2\n1\n")
    return p

def test_valid_result_admitted(tmp_path):
    r=validate_bfs3_result(fixture_result(tmp_path),mdp_count=2,reward_length=2,gamma=.95,horizon=2)
    assert r['admitted'] and all(r['checks'].values())

def test_trailing_bytes_rejected(tmp_path):
    p=fixture_result(tmp_path); p.write_text(p.read_text()+"junk")
    r=validate_bfs3_result(p,mdp_count=2,reward_length=2,gamma=.95,horizon=2)
    assert not r['admitted'] and not r['checks']['trailing_bytes']

def test_wrong_mdp_count_rejected(tmp_path):
    r=validate_bfs3_result(fixture_result(tmp_path),mdp_count=3,reward_length=2,gamma=.95,horizon=2)
    assert not r['admitted'] and not r['checks']['mdp_count']

def test_wrong_reward_length_rejected(tmp_path):
    r=validate_bfs3_result(fixture_result(tmp_path),mdp_count=2,reward_length=3,gamma=.95,horizon=2)
    assert not r['admitted'] and not r['checks']['reward_lengths']

def test_wrong_gamma_rejected(tmp_path):
    r=validate_bfs3_result(fixture_result(tmp_path),mdp_count=2,reward_length=2,gamma=.9,horizon=2)
    assert not r['admitted'] and not r['checks']['gamma']

def test_wrong_horizon_rejected(tmp_path):
    r=validate_bfs3_result(fixture_result(tmp_path),mdp_count=2,reward_length=2,gamma=.95,horizon=3)
    assert not r['admitted'] and not r['checks']['horizon']

def test_unsafe_flag_rejected(tmp_path):
    r=validate_bfs3_result(fixture_result(tmp_path),mdp_count=2,reward_length=2,gamma=.95,horizon=2,safe_simulations=False)
    assert not r['admitted'] and not r['checks']['safe_simulations']

def test_missing_result_rejected(tmp_path):
    with pytest.raises(ValueError): validate_bfs3_result(tmp_path/'missing',mdp_count=2,reward_length=2,gamma=.95,horizon=2)

def test_empty_result_rejected(tmp_path):
    p=tmp_path/'empty'; p.write_bytes(b'')
    with pytest.raises(ValueError): validate_bfs3_result(p,mdp_count=2,reward_length=2,gamma=.95,horizon=2)

def test_sha256_stable(tmp_path):
    p=tmp_path/'x'; p.write_bytes(b'abc')
    assert sha256_file(p)=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'

def test_build_commands_has_four_stages(tmp_path):
    c=build_bfs3_commands(dds_binary='dds',zlib_binary='zlib',distribution='dist',experiment='exp.zz',agent_file='a.dat',result_file='r.dat',offline_seed=1,run_seed=2)
    assert list(c)==['offline_agent_creation','agent_decompression','experiment_execution','result_decompression']

def test_offline_argv_contains_bfs3_params(tmp_path):
    c=build_bfs3_commands(dds_binary='dds',zlib_binary='zlib',distribution='dist',experiment='exp.zz',agent_file='a.dat',result_file='r.dat',offline_seed=1,run_seed=2)
    assert c['offline_agent_creation'][c['offline_agent_creation'].index('--agent')+1]=='BFS3Agent'
    for flag in ('--K','--C','--D'): assert flag in c['offline_agent_creation']

def test_run_argv_enables_safe_simulations(tmp_path):
    c=build_bfs3_commands(dds_binary='dds',zlib_binary='zlib',distribution='dist',experiment='exp.zz',agent_file='a.dat',result_file='r.dat',offline_seed=1,run_seed=2)
    assert '--safe_simulations' in c['experiment_execution']

def test_decompress_commands_use_zz_suffix(tmp_path):
    c=build_bfs3_commands(dds_binary='dds',zlib_binary='zlib',distribution='dist',experiment='exp.zz',agent_file='a.dat',result_file='r.dat',offline_seed=1,run_seed=2)
    assert c['agent_decompression'][-1]=='a.dat.zz' and c['result_decompression'][-1]=='r.dat.zz'
