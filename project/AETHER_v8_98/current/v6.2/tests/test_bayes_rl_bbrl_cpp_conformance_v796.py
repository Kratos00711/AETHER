from pathlib import Path
import pytest
from aether_v6.bayes_rl_bbrl_cpp_conformance_v796 import inspect_cpp_tree,validate_fixture_contract
def test_empty_tree_fails_closed(tmp_path):
 r=inspect_cpp_tree(tmp_path); assert r["status"]=="no_source" and not r["parity_established"]
def test_lexical_fixture_is_not_upstream_evidence(tmp_path):
 (tmp_path/"CMakeLists.txt").write_text("project(fixture)\n")
 (tmp_path/"fixture.cpp").write_text("class BEB { void bonus(); }; class SBOSS { void sample(); }; class BFS3 { void FSSS(); }; // --delta --C")
 r=inspect_cpp_tree(tmp_path); assert all(v["matched"] for v in r["checks"].values()); assert r["status"]=="lexical_candidates_found"; assert validate_fixture_contract(r); assert not r["upstream_source_verified"]
def test_fixture_cannot_claim_parity():
 with pytest.raises(ValueError): validate_fixture_contract({"parity_established":True})
