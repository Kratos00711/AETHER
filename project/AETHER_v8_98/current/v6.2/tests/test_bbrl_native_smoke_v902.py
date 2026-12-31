import sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "aether_v6"))
from bbrl_native_smoke_v902 import sha256_file, validate_parsed_result, build_artifact_record, admit_smoke

@pytest.fixture
def parsed():
    return {"mdp_count":30,"rlist_count":30,"next_mdp":30,"gamma":.95,"horizon":250,"safe_simulations":True,"trailing_bytes":0,"reward_lengths":[250]*30,"reward_vectors":[[0.0]*250 for _ in range(30)]}

def test_sha256_known_bytes(tmp_path):
    p=tmp_path/'x'; p.write_bytes(b'abc')
    assert sha256_file(p)=='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'

def test_sha256_missing_fails_closed(tmp_path):
    with pytest.raises(FileNotFoundError): sha256_file(tmp_path/'missing')

def test_valid_result_admitted(parsed): assert validate_parsed_result(parsed)['admitted']
def test_wrong_mdp_count_rejected(parsed): parsed['mdp_count']=29; assert not validate_parsed_result(parsed)['admitted']
def test_wrong_rlist_count_rejected(parsed): parsed['rlist_count']=29; assert not validate_parsed_result(parsed)['admitted']
def test_wrong_next_mdp_rejected(parsed): parsed['next_mdp']=29; assert not validate_parsed_result(parsed)['admitted']
def test_gamma_tolerance_rejected(parsed): parsed['gamma']=.951; assert not validate_parsed_result(parsed)['admitted']
def test_wrong_horizon_rejected(parsed): parsed['horizon']=249; assert not validate_parsed_result(parsed)['admitted']
def test_safe_simulations_false_rejected(parsed): parsed['safe_simulations']=False; assert not validate_parsed_result(parsed)['admitted']
def test_trailing_bytes_rejected(parsed): parsed['trailing_bytes']=1; assert not validate_parsed_result(parsed)['admitted']
def test_missing_reward_vector_rejected(parsed): parsed['reward_vectors'].pop(); assert not validate_parsed_result(parsed)['admitted']
def test_wrong_reward_length_rejected(parsed): parsed['reward_lengths'][0]=249; assert not validate_parsed_result(parsed)['admitted']
def test_artifact_manifest_hashes_file(tmp_path):
    (tmp_path/'a').write_text('evidence')
    rec=build_artifact_record(tmp_path,['a'])
    assert rec['all_present'] and rec['artifacts'][0]['bytes']==8 and len(rec['artifacts'][0]['sha256'])==64

def test_artifact_path_escape_rejected(tmp_path):
    with pytest.raises(ValueError): build_artifact_record(tmp_path,['../outside'])

def test_admission_requires_four_successful_stages(parsed):
    cmds=[{'exit_code':0} for _ in range(4)]
    art={'all_present':True,'artifacts':[{'path':'x'}]}
    assert admit_smoke(parsed,cmds,art)['admitted']
    assert not admit_smoke(parsed,cmds[:3],art)['admitted']

def test_admission_rejects_failed_stage(parsed):
    cmds=[{'exit_code':0} for _ in range(3)]+[{'exit_code':1}]
    assert not admit_smoke(parsed,cmds,{'all_present':True,'artifacts':[{}]})['admitted']

def test_admission_rejects_timeout(parsed):
    cmds=[{'exit_code':0} for _ in range(3)]+[{'exit_code':0,'timed_out':True}]
    assert not admit_smoke(parsed,cmds,{'all_present':True,'artifacts':[{}]})['admitted']
