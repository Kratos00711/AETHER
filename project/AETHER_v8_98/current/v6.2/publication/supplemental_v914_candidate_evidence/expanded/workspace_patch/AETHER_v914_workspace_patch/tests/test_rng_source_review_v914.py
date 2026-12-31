import json, re
from pathlib import Path

from audit_rng_experiment_sources_v730 import build_report

ROOT = Path(__file__).resolve().parents[1]
REC = json.loads((ROOT / "publication/v9_14_release_hardening/rng_review_v914.json").read_text())
TOK = r"random\.Random|default_rng|RandomState|\bseed\s*=|--seed|getrandbits|random\.seed|np\.random"


def test_added_scripts_have_manual_review_records():
    report = build_report(ROOT)
    paths = {e["path"] for e in report["entries"]}
    assert report["experiment_sources_reviewed"] == REC["reviewed_scripts_total"] == 38
    assert len(REC["added_since_v730"]) == 5
    for p in REC["added_since_v730"]:
        assert p in paths
        m = REC["manual_reviews"][p]
        assert m["manual_classification"] and m["rng_sources"] and m["confirmatory"]


def test_unflagged_seed_bearing_scripts_are_listed_in_the_record():
    report = build_report(ROOT)
    fresh = {}
    for e in report["entries"]:
        if e["classification"] == "no_static_rng_api_detected":
            hits = sorted(set(re.findall(TOK, (ROOT / e["path"]).read_text())))
            if hits:
                fresh[e["path"]] = hits
    assert fresh == REC["automated_seed_token_scan_of_no_static_rng_scripts"]


def test_record_does_not_authorize_confirmatory_use():
    assert REC["confirmatory_authorization"] is False
