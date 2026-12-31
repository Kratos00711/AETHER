"""Strict loader for v7.46 local calibration evidence (v7.48)."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from .budget_objective_contract_v742 import WorkConversionModel


def load_local_work_conversion_model(path, *, expected_hardware_fingerprint=None,
                                     expected_workload_fingerprint=None):
    payload=json.loads(Path(path).read_text())
    schema=payload.get('schema')
    if schema not in ('aether.local-native-work-calibration.v1','aether.local-native-work-calibration.v2'):
        raise ValueError('unsupported calibration schema')
    claimed=payload.get('calibration_manifest_sha256')
    unsigned=dict(payload); unsigned.pop('calibration_manifest_sha256',None)
    canonical=json.dumps(unsigned,sort_keys=True,separators=(',',':')).encode()
    actual=hashlib.sha256(canonical).hexdigest()
    if claimed!=actual: raise ValueError('calibration manifest digest mismatch')
    if expected_hardware_fingerprint is not None and payload.get('hardware_fingerprint')!=expected_hardware_fingerprint:
        raise ValueError('calibration hardware fingerprint mismatch')
    if expected_workload_fingerprint is not None and payload.get('workload_fingerprint')!=expected_workload_fingerprint:
        raise ValueError('calibration workload fingerprint mismatch')
    factors=payload.get('conversion_factors_seconds_per_native_unit')
    if not isinstance(factors,dict) or not factors: raise ValueError('calibration factors missing')
    if schema.endswith('.v2'):
        uncertainty=payload.get('factor_uncertainty')
        if not isinstance(uncertainty,dict) or set(uncertainty)!=set(factors):
            raise ValueError('calibration uncertainty coverage mismatch')
        if payload.get('uncertainty_method')!='percentile bootstrap confidence interval for the median; resample measured replicate-level seconds-per-native-unit values':
            raise ValueError('unsupported calibration uncertainty method')
        level=payload.get('uncertainty_confidence_level')
        if level!=0.95: raise ValueError('unsupported calibration confidence level')
        for unit,factor in factors.items():
            item=uncertainty[unit]
            lo=item.get('lower_95_seconds_per_native_unit'); hi=item.get('upper_95_seconds_per_native_unit')
            if (not isinstance(lo,(int,float)) or isinstance(lo,bool) or
                not isinstance(hi,(int,float)) or isinstance(hi,bool) or
                not (0 < lo <= float(factor) <= hi) or
                item.get('median_seconds_per_native_unit')!=factor or
                item.get('replicate_count',0)<3):
                raise ValueError(f'invalid calibration uncertainty for {unit}')
    model=WorkConversionModel(
        model_id=payload['calibration_id'],reference_unit=payload['reference_unit'],
        factors=tuple(sorted((str(k),float(v)) for k,v in factors.items())),
        calibration_manifest_sha256=claimed,
        hardware_fingerprint=payload['hardware_fingerprint'],
        workload_fingerprint=payload['workload_fingerprint'])
    model.validate()
    return model
