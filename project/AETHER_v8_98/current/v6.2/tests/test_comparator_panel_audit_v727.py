import hashlib
from dataclasses import replace

import pytest

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_resource_accounting_v664 import ResourceCaps, ResourceRecord
from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
from aether_v6.comparator_panel_audit_v727 import audit_contract_panel
from aether_v6.evaluation_contract_v719 import build_preregistration_contract


def h(value):
    return hashlib.sha256(value.encode()).hexdigest()


def build_contract(*, mode="equal_wallclock", units=("unit-a", "unit-a"), cost_model=None):
    specs = [
        ComparatorEligibilitySpec(
            method_id=f"m{i+1}", objective_id="regret", evaluation_unit="episode",
            evaluation_world_manifest_sha256=h("world"), budget_mode=mode,
            native_work_unit=unit,
            cost_model_id=cost_model,
            hardware_fingerprint="same-hardware" if mode == "equal_wallclock" else None,
            wallclock_measurement_method="perf_counter" if mode == "equal_wallclock" else None,
        )
        for i, unit in enumerate(units)
    ]
    evidence = {cost_model: h("reviewed-cost-model")} if cost_model else None
    return build_preregistration_contract(
        contract_id="panel-contract-v727", methods=specs, cost_model_evidence=evidence
    )


def records(mode="equal_wallclock", units=("unit-a", "unit-a")):
    return [
        ResourceRecord(
            method_id=f"m{i+1}", condition_id="condition", budget_mode=mode,
            test_seed_block="heldout", test_seed_manifest_sha256=h("seeds"),
            evaluation_world_manifest_sha256=h("world"),
            hardware_fingerprint="same-hardware", software_fingerprint="same-software",
            test_episodes=100, native_work_unit=unit, native_work_count=10,
            end_to_end_wall_seconds=1.0,
            wallclock_measurement_method="perf_counter" if mode == "equal_wallclock" else None,
        ).validate()
        for i, unit in enumerate(units)
    ]


def test_contract_panel_audit_requires_exact_roster_and_parity():
    contract = build_contract()
    out = audit_contract_panel(
        contract, records(), required_fields=["test_episodes", "end_to_end_wall_seconds"],
        caps=ResourceCaps(end_to_end_wall_seconds=2.0),
    )
    assert out["eligible"]
    assert out["confirmatory_authorized"] is False
    assert out["panel_audit"]["roster_complete"]


def test_contract_panel_audit_rejects_missing_or_extra_method():
    contract = build_contract()
    with pytest.raises(ValueError, match="method roster mismatch"):
        audit_contract_panel(
            contract, records()[:1], required_fields=["test_episodes"],
            caps=ResourceCaps(end_to_end_wall_seconds=2.0),
        )


def test_contract_panel_audit_rejects_native_unit_drift():
    contract = build_contract()
    bad = records()
    bad[0] = replace(bad[0], native_work_unit="different-unit").validate()
    with pytest.raises(ValueError, match="native_work_unit does not match contract"):
        audit_contract_panel(
            contract, bad, required_fields=["test_episodes"],
            caps=ResourceCaps(end_to_end_wall_seconds=2.0),
        )


def test_contract_panel_audit_rejects_contract_world_drift():
    contract = build_contract()
    bad = records()
    bad[1] = replace(bad[1], evaluation_world_manifest_sha256=h("other-world")).validate()
    with pytest.raises(ValueError, match="evaluation_world_manifest_sha256"):
        audit_contract_panel(
            contract, bad, required_fields=["test_episodes"],
            caps=ResourceCaps(end_to_end_wall_seconds=2.0),
        )


def test_heterogeneous_simulation_units_fail_closed_even_with_cost_model_id():
    contract = build_contract(mode="equal_simulation", units=("unit-a", "unit-b"), cost_model="shared-cost-model")
    bad_records = records(mode="equal_simulation", units=("unit-a", "unit-b"))
    with pytest.raises(ValueError, match="independently reviewed converted-work record"):
        audit_contract_panel(
            contract, bad_records, required_fields=["test_episodes"],
            caps=ResourceCaps(native_work_count=20),
        )



def test_equal_wallclock_contract_requires_recorded_clock_method():
    contract = build_contract()
    bad = records()
    bad[0] = replace(bad[0], wallclock_measurement_method=None).validate()
    with pytest.raises(ValueError, match="wallclock_measurement_method"):
        audit_contract_panel(
            contract, bad, required_fields=["test_episodes"],
            caps=ResourceCaps(end_to_end_wall_seconds=2.0),
        )


def test_heterogeneous_simulation_units_accept_only_reviewed_exact_conversion():
    contract = build_contract(mode="equal_simulation", units=("unit-a", "unit-b"), cost_model="shared-cost-model")
    panel_records = records(mode="equal_simulation", units=("unit-a", "unit-b"))
    conversion = {
        "schema": "aether.converted-work.v1",
        "review_status": "independently_reviewed",
        "reviewer": "reviewer-2",
        "reviewed_at": "2026-12-04T12:00:00+00:00",
        "review_basis": "predeclared operation-count calibration on a shared reference workload",
        "independence_statement": "reviewer did not implement either comparator",
        "common_work_unit": "reference_work_units",
        "cost_model_id": "shared-cost-model",
        "methods": [
            {"method_id": "m1", "native_work_unit": "unit-a", "numerator": 2,
             "denominator": 1, "calibration_basis": "two reference operations per unit-a",
             "evidence_sha256": h("evidence-a")},
            {"method_id": "m2", "native_work_unit": "unit-b", "numerator": 1,
             "denominator": 1, "calibration_basis": "one reference operation per unit-b",
             "evidence_sha256": h("evidence-b")},
        ],
    }
    out = audit_contract_panel(
        contract, panel_records, required_fields=["test_episodes", "native_work_count"],
        caps=ResourceCaps(native_work_count=25), converted_work_record=conversion,
    )
    assert out["eligible"]
    assert out["converted_work_audit"]["converted_work_counts"] == {"m1": 20, "m2": 10}
    assert out["panel_audit"]["native_work_units"] == {"m1": "unit-a", "m2": "unit-b"}
    assert out["panel_audit"]["converted_work_unit"] == "reference_work_units"


def test_converted_work_rejects_non_integral_conversion_and_roster_drift():
    contract = build_contract(mode="equal_simulation", units=("unit-a", "unit-b"), cost_model="shared-cost-model")
    panel_records = records(mode="equal_simulation", units=("unit-a", "unit-b"))
    conversion = {
        "schema": "aether.converted-work.v1", "review_status": "independently_reviewed",
        "reviewer": "reviewer-2", "reviewed_at": "2026-12-04T12:00:00+00:00",
        "review_basis": "basis", "independence_statement": "independent",
        "common_work_unit": "reference_work_units",
        "cost_model_id": "shared-cost-model",
        "methods": [
            {"method_id": "m1", "native_work_unit": "unit-a", "numerator": 1,
             "denominator": 3, "calibration_basis": "basis", "evidence_sha256": h("a")},
            {"method_id": "m2", "native_work_unit": "unit-b", "numerator": 1,
             "denominator": 1, "calibration_basis": "basis", "evidence_sha256": h("b")},
        ],
    }
    with pytest.raises(ValueError, match="exact integer"):
        audit_contract_panel(contract, panel_records, required_fields=["test_episodes"],
            caps=ResourceCaps(native_work_count=25), converted_work_record=conversion)
    conversion["methods"].pop()
    with pytest.raises(ValueError, match="roster"):
        audit_contract_panel(contract, panel_records, required_fields=["test_episodes"],
            caps=ResourceCaps(native_work_count=25), converted_work_record=conversion)


def test_converted_work_v2_binds_reviewer_and_archived_artifact_digest(tmp_path):
    import hashlib
    from pathlib import Path
    contract = build_contract(mode="equal_simulation", units=("unit-a", "unit-b"), cost_model="shared-cost-model")
    panel_records = records(mode="equal_simulation", units=("unit-a", "unit-b"))
    a = tmp_path / "calibration_a.json"; b = tmp_path / "calibration_b.json"
    a.write_text('{"reference_operations": 2}\n'); b.write_text('{"reference_operations": 1}\n')
    conversion = {
        "schema":"aether.converted-work.v2", "review_status":"independently_reviewed",
        "reviewer":"reviewer-2", "reviewer_identity":"orcid:0000-0000-0000-0001",
        "reviewed_at":"2026-12-04T12:00:00+00:00", "review_basis":"predeclared shared reference workload",
        "independence_statement":"reviewer did not implement either comparator",
        "common_work_unit":"reference_work_units", "cost_model_id":"shared-cost-model",
        "methods":[
          {"method_id":"m1","native_work_unit":"unit-a","numerator":2,"denominator":1,
           "calibration_basis":"two operations per unit-a","evidence_sha256":hashlib.sha256(a.read_bytes()).hexdigest(),"evidence_artifact_path":"calibration_a.json"},
          {"method_id":"m2","native_work_unit":"unit-b","numerator":1,"denominator":1,
           "calibration_basis":"one operation per unit-b","evidence_sha256":hashlib.sha256(b.read_bytes()).hexdigest(),"evidence_artifact_path":"calibration_b.json"},
        ]}
    with pytest.raises(ValueError,match="requires artifact_root"):
        audit_contract_panel(contract,panel_records,required_fields=["test_episodes","native_work_count"],
          caps=ResourceCaps(native_work_count=25),converted_work_record=conversion)
    out=audit_contract_panel(contract,panel_records,required_fields=["test_episodes","native_work_count"],
      caps=ResourceCaps(native_work_count=25),converted_work_record=conversion,artifact_root=tmp_path)
    assert out["converted_work_audit"]["artifact_paths_bound"] is True
    assert out["converted_work_audit"]["artifact_presence_verified"] is True
    from aether_v6.comparator_panel_audit_v727 import validate_converted_work_record
    verified=validate_converted_work_record(conversion,panel_records,artifact_root=tmp_path)
    assert verified["artifact_presence_verified"] is True
    b.write_text("tampered\n")
    with pytest.raises(ValueError,match="digest mismatch"):
        validate_converted_work_record(conversion,panel_records,artifact_root=tmp_path)


def test_converted_work_v2_rejects_unsafe_or_missing_artifact_paths(tmp_path):
    import hashlib
    from aether_v6.comparator_panel_audit_v727 import validate_converted_work_record
    panel_records = records(mode="equal_simulation", units=("unit-a", "unit-b"))
    base = {"schema":"aether.converted-work.v2", "review_status":"independently_reviewed",
      "reviewer":"reviewer", "reviewer_identity":"reviewer:opaque-id",
      "reviewed_at":"2026-12-04T12:00:00+00:00", "review_basis":"basis",
      "independence_statement":"independent", "common_work_unit":"common",
      "cost_model_id":"shared-cost-model", "methods":[]}
    for method,unit in (("m1","unit-a"),("m2","unit-b")):
      base["methods"].append({"method_id":method,"native_work_unit":unit,"numerator":1,"denominator":1,
        "calibration_basis":"basis","evidence_sha256":hashlib.sha256(b"artifact").hexdigest(),
        "evidence_artifact_path":"../escape.json" if method=="m1" else "missing.json"})
    with pytest.raises(ValueError,match="safe relative path"):
      validate_converted_work_record(base,panel_records,artifact_root=tmp_path)
    base["methods"][0]["evidence_artifact_path"]="valid.json"
    with pytest.raises(ValueError,match="missing"):
      validate_converted_work_record(base,panel_records,artifact_root=tmp_path)


def test_converted_work_v3_binds_evidence_to_workspace_manifest(tmp_path):
    import json
    from aether_v6.artifact_manifest_v737 import build_artifact_manifest
    a=tmp_path/'calibration_a.json'; b=tmp_path/'calibration_b.json'
    a.write_text('{"ops":2}\n'); b.write_text('{"ops":1}\n')
    manifest=build_artifact_manifest(tmp_path,['calibration_a.json','calibration_b.json'])
    manifest_path=tmp_path/'evidence_manifest.json'
    manifest_path.write_text(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n')
    conversion={
      'schema':'aether.converted-work.v3','review_status':'independently_reviewed',
      'reviewer':'reviewer-3','reviewer_identity':'reviewer:independent-3',
      'reviewed_at':'2026-12-04T18:00:00+00:00','review_basis':'predeclared calibration fixture',
      'independence_statement':'reviewer did not implement comparators',
      'common_work_unit':'reference_work_units','cost_model_id':'shared-cost-model',
      'artifact_manifest_path':'evidence_manifest.json','artifact_manifest_sha256':manifest['manifest_sha256'],
      'methods':[
       {'method_id':'m1','native_work_unit':'unit-a','numerator':2,'denominator':1,
        'calibration_basis':'two ops per unit','evidence_sha256':hashlib.sha256(a.read_bytes()).hexdigest(),
        'evidence_artifact_path':'calibration_a.json'},
       {'method_id':'m2','native_work_unit':'unit-b','numerator':1,'denominator':1,
        'calibration_basis':'one op per unit','evidence_sha256':hashlib.sha256(b.read_bytes()).hexdigest(),
        'evidence_artifact_path':'calibration_b.json'}]}
    contract=build_contract(mode='equal_simulation',units=('unit-a','unit-b'),cost_model='shared-cost-model')
    out=audit_contract_panel(contract,records(mode='equal_simulation',units=('unit-a','unit-b')),
      required_fields=['test_episodes','native_work_count'],caps=ResourceCaps(native_work_count=25),
      converted_work_record=conversion,artifact_root=tmp_path)
    assert out['converted_work_audit']['artifact_manifest_bound'] is True
    assert out['converted_work_audit']['artifact_presence_verified'] is True
    assert out['converted_work_audit']['converted_work_counts']=={'m1':20,'m2':10}
    b.write_text('tampered\n')
    with pytest.raises(ValueError,match='content mismatch'):
      audit_contract_panel(contract,records(mode='equal_simulation',units=('unit-a','unit-b')),
       required_fields=['test_episodes','native_work_count'],caps=ResourceCaps(native_work_count=25),
       converted_work_record=conversion,artifact_root=tmp_path)
