import json
from pathlib import Path
import pytest
from aether_v6.local_calibration_loader_v748 import load_local_work_conversion_model

ARTIFACT=Path(__file__).parents[1]/'diagnostics'/'LOCAL_NATIVE_WORK_CALIBRATION_v746.json'

def test_local_calibration_loads_as_fingerprinted_work_conversion_model():
    model=load_local_work_conversion_model(ARTIFACT)
    assert model.reference_unit=='seconds'
    assert len(model.factors)>=4
    assert model.convert('bamcp_root_simulations',2)>0

def test_local_calibration_rejects_wrong_machine_fingerprint():
    with pytest.raises(ValueError,match='hardware fingerprint'):
        load_local_work_conversion_model(ARTIFACT,expected_hardware_fingerprint='0'*64)

def test_local_calibration_rejects_tampered_factor(tmp_path):
    data=json.loads(ARTIFACT.read_text())
    data['conversion_factors_seconds_per_native_unit']['bamcp_root_simulations']*=2
    p=tmp_path/'tampered.json'; p.write_text(json.dumps(data))
    with pytest.raises(ValueError,match='digest mismatch'):
        load_local_work_conversion_model(p)


def test_v750_calibration_v2_validates_bootstrap_uncertainty():
    v2=ARTIFACT.with_name('LOCAL_NATIVE_WORK_CALIBRATION_v750.json')
    model=load_local_work_conversion_model(v2)
    assert model.convert('bamcp_root_simulations',1)>0


def test_v750_calibration_rejects_uncertainty_interval_tampering(tmp_path):
    v2=ARTIFACT.with_name('LOCAL_NATIVE_WORK_CALIBRATION_v750.json')
    data=json.loads(v2.read_text())
    data['factor_uncertainty']['bamcp_root_simulations']['lower_95_seconds_per_native_unit']=0
    import hashlib
    data.pop('calibration_manifest_sha256',None)
    data['calibration_manifest_sha256']=hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    p=tmp_path/'bad-interval.json'; p.write_text(json.dumps(data))
    with pytest.raises(ValueError,match='uncertainty'):
        load_local_work_conversion_model(p)
