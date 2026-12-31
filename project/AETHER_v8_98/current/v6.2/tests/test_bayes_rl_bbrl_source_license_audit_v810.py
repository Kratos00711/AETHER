import json
from aether_v6.bayes_rl_bbrl_source_license_audit_v810 import audit_bbrl_source_v810

def test_missing_source_is_explicit():
    r=audit_bbrl_source_v810(None)
    assert r["status"]=="no_source_snapshot"
    assert not r["license_text_verified"]
    assert not r["claims"]["native_buildability"]

def test_synthetic_source_inventory_is_not_promoted_to_upstream_evidence(tmp_path):
    (tmp_path/"CMakeLists.txt").write_text("cmake_minimum_required(VERSION 3.10)\nproject(BBRL)\nadd_subdirectory(src)\nadd_library(bbrl_core core.cpp)\ntarget_link_libraries(bbrl_core PUBLIC m)\n")
    (tmp_path/"LICENSE.md").write_text("GNU GENERAL PUBLIC LICENSE\nVersion 2, June 1991\n")
    src=tmp_path/"src"; src.mkdir()
    (src/"BFS3.cpp").write_text("class BFS3Agent {};")
    (src/"SBOSS.cpp").write_text("class SBOSSAgent {};")
    (src/"BEB.cpp").write_text("class BEBAgent {};")
    r=audit_bbrl_source_v810(tmp_path)
    assert r["status"]=="snapshot_not_commit_pinned"
    assert r["cpp_file_count"]==3
    assert r["all_three_agent_classes_found"]
    assert r["license_text_verified"]
    assert r["cmake_graph_available"]
    assert r["cmake_targets"]
    assert r["claims"]["algorithm_parity"] is False
