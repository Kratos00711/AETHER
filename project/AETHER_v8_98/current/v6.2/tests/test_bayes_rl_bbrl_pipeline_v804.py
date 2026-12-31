from aether_v6.bayes_rl_bbrl_reproducibility_v800 import canonical_case_set,build_run_manifest
from aether_v6.bayes_rl_bbrl_protocol_v801 import build_request,validate_response
from aether_v6.bayes_rl_bbrl_semantic_contract_v802 import validate_extended_record
from aether_v6.bayes_rl_bbrl_paired_analysis_v803 import align_paired_records,paired_bootstrap_interval,paired_sign_test
from aether_v6.bayes_rl_bbrl_evidence_ledger_v804 import build_ledger,verify_ledger

def test_fixture_pipeline_from_case_set_to_ledger():
    cases=[{"method":"SBOSS","seed":3,"case_id":"fixture-a","budget":50}]
    case_set=canonical_case_set(cases)
    request=build_request(run_id="fixture-run",case_set_sha256=case_set["sha256"],cases=cases,requested_methods=["SBOSS"])
    record={"schema":"aether.bbrl.semantic_record.v799","method":"SBOSS","seed":3,"case_id":"fixture-a","budget":50,"action_count":4,"state_count":8,"value_estimate":2.5,"policy_value":2.4,"posterior_mass_sum":1.0,"posterior_row_sums":[1.0,1.0],"decision_regret":0.1,"computation":{"budget_used":45,"simulations":45}}
    assert validate_extended_record(record)["valid"]
    response={"schema":"aether.bbrl.protocol_response.v801","protocol_version":1,"run_id":request["run_id"],"case_set_sha256":request["case_set_sha256"],"request_sha256":request["request_sha256"],"status":"completed","records":[{"method":"SBOSS","seed":3,"case_id":"fixture-a","budget":50}]}
    assert validate_response(response,request=request)["valid"]
    paired=align_paired_records([{"case_id":"fixture-a","seed":3,"budget":50,"policy_value":2.0}],[{"case_id":"fixture-a","seed":3,"budget":50,"policy_value":2.4}])
    summary=paired_bootstrap_interval(paired,resamples=200)
    summary["sign_test"]=paired_sign_test(paired)
    manifest=build_run_manifest(case_set=case_set,reference_digest="a"*64,native_digest=None,toolchain={"kind":"fixture"},environment={"kind":"local_test"})
    ledger=build_ledger(run_manifest=manifest,protocol_request=request,semantic_records=[record],paired_summary=summary,provenance_class="fixture")
    assert verify_ledger(ledger)["valid"]
    assert ledger["claims"]["native_execution_proven"] is False
    assert ledger["claims"]["algorithm_parity_proven"] is False
