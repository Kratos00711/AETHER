import json
from pathlib import Path

def test_calibration_script_has_explicit_nontransferability_boundaries():
    p=Path(__file__).parents[1]/'tools'/'run_budget_calibration_v746.py'
    s=p.read_text()
    assert 'not a universal algorithm-work equivalence' in s
    assert 'seconds_per_native_unit_median' in s
