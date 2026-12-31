"""Bounded static experiment-to-adapter import graph audit tests."""
import importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("launch_audit_v731",ROOT/"tools/audit_experiment_launch_paths_v731.py")
MOD=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(MOD)
def test_all_experiment_scripts_have_bounded_launch_path_inventory():
 report=MOD.build(ROOT); n=report["experiment_scripts"]
 assert n == len(report["entries"]) and n >= 33
 assert report["confirmatory_authorization"] is False
def test_registered_adapter_absence_is_not_misreported_as_no_experiment():
 report=MOD.build(ROOT); n=report["experiment_scripts"]
 assert all(sum(x.values())==n for x in report["family_path_counts"].values())
 entry=next(x for x in report["entries"] if x["experiment"].endswith("budget_matched_policy_uct_v631.py"))
 assert any(x["module"]=="aether_v6.uct_rollout_sampler" for x in entry["direct_aether_imports"])
 assert entry["registered_family_paths"]["uct"]["status"]=="not_found_in_resolved_import_graph"
 assert entry["direct_imported_symbol_calls"]
