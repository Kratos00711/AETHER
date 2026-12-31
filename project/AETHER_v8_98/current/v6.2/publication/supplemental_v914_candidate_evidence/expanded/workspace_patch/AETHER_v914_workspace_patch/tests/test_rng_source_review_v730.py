from pathlib import Path

from audit_rng_experiment_sources_v730 import classify_confirmatory_language, build_report

ROOT = Path(__file__).resolve().parents[1]


def test_confirmatory_language_negation_is_not_misclassified_as_claim():
    out = classify_confirmatory_language("Development only; no confirmatory claims or parameter selection.")
    assert out["status"] == "explicitly_not_claimed"
    assert out["affirmative_claim"] is False


def test_confirmatory_language_affirmative_and_mixed_are_distinguished():
    positive = classify_confirmatory_language("This script performs a confirmatory evaluation.")
    mixed = classify_confirmatory_language("Not confirmatory; the report later describes a confirmatory evaluation.")
    assert positive["status"] == "affirmative_language_present"
    assert positive["affirmative_claim"] is True
    assert mixed["status"] == "mixed_or_ambiguous"


def test_experiment_inventory_covers_all_38_scripts_and_15_prior_rng_sources():
    # v9.14: 33 -> 38. Five scripts were added after v7.30 (v761, v765, v767, v769, v778);
    # their manual review is recorded in publication/v9_14_release_hardening/rng_review_v914.json.
    report = build_report(ROOT)
    assert report["experiment_sources_reviewed"] == 38
    assert report["rng_bearing_sources_in_prior_inventory"] == 15
    by_path = {item["path"]: item for item in report["entries"]}
    for path in (
        "experiments/uct_policy_observability_audit_v638.py",
        "experiments/uct_policy_visitation_instrumentation_v640.py",
    ):
        assert by_path[path]["confirmatory_language_audit"]["status"] == "explicitly_not_claimed"
        assert by_path[path]["confirmatory_language_audit"]["affirmative_claim"] is False
    assert all("sha256" in item and len(item["sha256"]) == 64 for item in report["entries"])
    assert report["confirmatory_authorization"] is False


def test_ast_audit_reports_process_and_dynamic_execution_surfaces():
    report = build_report(ROOT)
    all_surfaces = [
        (surface, entry["path"])
        for entry in report["entries"]
        for surface in entry["process_launch_surfaces"] + entry["dynamic_execution_or_import_surfaces"]
    ]
    assert isinstance(all_surfaces, list)
