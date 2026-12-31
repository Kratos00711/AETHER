import json
from pathlib import Path
from aether_v6.bayes_rl_bbrl_source_audit_v788 import audit_source_tree


def test_audit_maps_classes_flags_targets_and_hashes(tmp_path):
    src=tmp_path/"src"; out=tmp_path/"out"; src.mkdir()
    cpp='''// class BEBAgent should be ignored in comment\n#include <string>\nclass BFS3Agent {\n  void plan() { int x = 1; }\n};\nconst char* flag = "--delta";\nconst char* cap = "--C";\n/* --delta fake */\n'''
    (src/"BFS3Agent.cpp").write_text(cpp)
    (src/"SBOSSAgent.hpp").write_text('struct SBOSSAgent { int x; };\n')
    (src/"CMakeLists.txt").write_text('add_library(bbrl_core src.cpp)\nadd_executable(run main.cpp)\n')
    (src/"LICENSE").write_text("GPL-2.0")
    report=audit_source_tree(src,out)
    assert {x["symbol"] for x in report["symbol_hits"]} == {"BFS3Agent","SBOSSAgent"}
    assert {x["option"] for x in report["option_hits"]} == {"--delta","--C"}
    assert {x["target"] for x in report["cmake_targets"]} == {"bbrl_core","run"}
    assert report["license_files"][0]["path"] == "LICENSE"
    assert all(len(x["sha256"]) == 64 for x in report["symbol_hits"])
    loaded=json.loads((out/"AETHER_BBRL_SOURCE_LEXICAL_AUDIT_v788.json").read_text())
    assert loaded["interpretation"]["native_semantic_parity_claimed"] if "native_semantic_parity_claimed" in loaded["interpretation"] else loaded["interpretation"]["claims_native_parity"] is False
    assert (out/"AETHER_BBRL_SOURCE_LEXICAL_AUDIT_v788.md").is_file()


def test_ignores_comment_only_flags_and_symbol_mentions(tmp_path):
    src=tmp_path/"src"; out=tmp_path/"out"; src.mkdir()
    (src/"x.cpp").write_text('// --delta class BFS3Agent {}\n/* --C */\nint main(){return 0;}\n')
    r=audit_source_tree(src,out)
    assert r["symbol_hits"] == []
    assert r["option_hits"] == []
