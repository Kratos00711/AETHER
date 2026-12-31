import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FAMILY_ENTRYPOINTS = {
    "bandit_pipeline_v681_v682.py": ["run_bandit_comparator_episode"],
    "voc_pipeline_v683_v684.py": ["run_voc_comparator_episode"],
    "bmps_pipeline_v691.py": ["run_bmps_full_pipeline"],
    "search_pipeline_v687_v688.py": ["run_bamcp_search_pipeline", "run_uct_search_pipeline"],
    "advanced_baseline_pipeline_v692_v693.py": ["run_exact_dp_decision_pipeline", "run_dqn_lifecycle_pipeline"],
}


def _function_node(tree, name):
    return next(node for node in ast.walk(tree)
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name)


def test_every_direct_family_entrypoint_passes_contract_to_completed_record_audit():
    for filename, names in FAMILY_ENTRYPOINTS.items():
        tree = ast.parse((ROOT / "src" / "aether_v6" / filename).read_text())
        for name in names:
            fn = _function_node(tree, name)
            args = {arg.arg for arg in fn.args.args + fn.args.kwonlyargs}
            assert "evaluation_contract" in args, (filename, name, "missing contract parameter")
            calls = [node for node in ast.walk(fn) if isinstance(node, ast.Call)]
            audited = any(
                (isinstance(node.func, ast.Name) and node.func.id == "audit_contract_record")
                or (isinstance(node.func, ast.Attribute) and node.func.attr == "audit_contract_record")
                for node in calls
            )
            forwarded = any(
                isinstance(node.func, ast.Name) and node.func.id == "run_comparator_pipeline"
                and any(k.arg == "evaluation_contract" and isinstance(k.value, ast.Name)
                        and k.value.id == "evaluation_contract" for k in node.keywords)
                for node in calls
            )
            forwarded_search = any(
                any(k.arg == "evaluation_contract" and isinstance(k.value, ast.Name)
                    and k.value.id == "evaluation_contract" for k in node.keywords)
                for node in calls
            )
            assert audited or forwarded or forwarded_search, (filename, name, "contract not forwarded/audited")


def test_whole_adapter_isolation_no_longer_selects_process_fork_context():
    source = (ROOT / "src" / "aether_v6" / "isolated_lifecycle_v700.py").read_text()
    tree = ast.parse(source)
    fork_contexts = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                     and isinstance(node.func, ast.Attribute) and node.func.attr == "get_context"
                     and node.args and isinstance(node.args[0], ast.Constant)
                     and node.args[0].value == "fork"]
    assert not fork_contexts
    assert 'get_context("spawn")' in source
