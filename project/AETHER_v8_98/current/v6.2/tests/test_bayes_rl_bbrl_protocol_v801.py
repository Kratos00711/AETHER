import hashlib
import pytest
from aether_v6.bayes_rl_bbrl_protocol_v801 import build_request, validate_response
from aether_v6.bayes_rl_bbrl_reproducibility_v800 import canonical_case_set

def request():
    cases=[{"method":"SBOSS","seed":1,"case_id":"c1","budget":20}]
    digest=canonical_case_set(cases)["sha256"]
    return build_request(run_id="r1",case_set_sha256=digest,cases=cases,requested_methods=["SBOSS"])

def test_request_digest_stable():
    a=request(); b=request(); assert a["request_sha256"]==b["request_sha256"]

def test_rejects_bad_digest():
    with pytest.raises(ValueError): build_request(run_id="r",case_set_sha256="x",cases=[{"method":"SBOSS","seed":1,"case_id":"c","budget":1}],requested_methods=["SBOSS"])

def test_rejects_duplicate_methods():
    with pytest.raises(ValueError): build_request(run_id="r",case_set_sha256="a"*64,cases=[{"method":"SBOSS","seed":1,"case_id":"c","budget":1}],requested_methods=["SBOSS","SBOSS"])

def test_response_binds_request_identity():
    q=request(); r={"schema":"aether.bbrl.protocol_response.v801","protocol_version":1,"run_id":q["run_id"],"case_set_sha256":q["case_set_sha256"],"request_sha256":q["request_sha256"],"status":"completed","records":[{"method":"SBOSS","seed":1,"case_id":"c1","budget":20}]}
    assert validate_response(r,request=q)["valid"]
    r["run_id"]="other"
    with pytest.raises(ValueError): validate_response(r,request=q)

def test_rejects_wrong_case_identity():
    q=request(); r={"schema":"aether.bbrl.protocol_response.v801","protocol_version":1,"run_id":q["run_id"],"case_set_sha256":q["case_set_sha256"],"request_sha256":q["request_sha256"],"status":"completed","records":[{"method":"SBOSS","seed":9,"case_id":"c1","budget":20}]}
    with pytest.raises(ValueError): validate_response(r,request=q)

def test_rejects_partial_response():
    with pytest.raises(ValueError): validate_response({"status":"completed"},request=request())
