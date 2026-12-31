from tools.audit_seed_transform_lineage_v946 import build


def test_seed_transform_audit_finds_nested_arithmetic_and_xor_without_noise(tmp_path):
    source = tmp_path / "src" / "synthetic.py"
    source.parent.mkdir()
    source.write_text(
        "def run(seed, index, count):\n"
        "    child_seed = seed ^ 0xABC\n"
        "    return library.call(seed=child_seed + index * 1009, unrelated=count + 2)\n",
        encoding="utf-8",
    )
    report = build(tmp_path, ["src"])
    rows = report["files"][0]["transform_candidates"]
    assert report["python_files_scanned"] == 1
    assert len(rows) == 2
    assert {row["transform_family"] for row in rows} == {"xor", "arithmetic_or_bitwise"}
    handoff = next(row for row in rows if row["context"] == "keyword_handoff:seed")
    assert handoff["operators"] == ["Add", "Mult"]
    assert "child_seed + index * 1009" in handoff["normalized_expression"]


def test_seed_set_collision_checks_and_collection_counts_are_not_transform_candidates(tmp_path):
    source = tmp_path / "src" / "checks.py"
    source.parent.mkdir()
    source.write_text(
        "def check(train_seed_set, selection_seed_set, seeds, n):\n"
        "    SEED_CALLS = {'seed', 'random_state'}\n"
        "    overlap = train_seed_set & selection_seed_set\n"
        "    detected = {'seed'} & SEED_CALLS\n"
        "    work = n * len(seeds)\n"
        "    return overlap, detected, work\n",
        encoding="utf-8",
    )
    report = build(tmp_path, ["src"])
    assert report["transform_candidate_count"] == 0


def test_seed_transform_audit_reports_parse_errors(tmp_path):
    source = tmp_path / "tools" / "bad.py"
    source.parent.mkdir()
    source.write_text("seed = (\n", encoding="utf-8")
    report = build(tmp_path, ["tools"])
    assert len(report["parse_errors"]) == 1
    assert report["transform_candidate_count"] == 0
