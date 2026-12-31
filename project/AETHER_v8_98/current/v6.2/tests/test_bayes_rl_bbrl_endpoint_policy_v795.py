import pytest
from aether_v6.bayes_rl_bbrl_endpoint_policy_v795 import build_endpoint_plan
SHA="0123456789abcdef0123456789abcdef01234567"
def test_plan_pins_all_endpoints_to_same_commit():
 p=build_endpoint_plan("owner","repo",SHA); assert p["commit_sha"]==SHA and all(SHA in u for u in p["endpoints"]); assert not p["source_acquired"]
def test_rejects_short_or_uppercase_sha():
 with pytest.raises(ValueError): build_endpoint_plan("o","r","abc")
 with pytest.raises(ValueError): build_endpoint_plan("o","r",SHA.upper())
def test_rejects_path_traversal():
 with pytest.raises(ValueError): build_endpoint_plan("../evil","r",SHA)
