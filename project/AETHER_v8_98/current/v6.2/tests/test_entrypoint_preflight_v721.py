"""Every direct comparator-family entrypoint checks supplied preflight first."""
import hashlib
import pytest
from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
from aether_v6.evaluation_contract_v719 import build_preregistration_contract

WORLD = hashlib.sha256(b"entrypoint-preflight-world").hexdigest()


def _contract():
    specs = [ComparatorEligibilitySpec(
        method_id=name, objective_id="regret", evaluation_unit="episode",
        evaluation_world_manifest_sha256=WORLD, budget_mode="equal_simulation",
        native_work_unit="same_unit",
    ) for name in ("method-a", "method-b")]
    return build_preregistration_contract(contract_id="entrypoint-v721", methods=specs)


@pytest.mark.parametrize("call", [
    lambda c: __import__("aether_v6.bandit_pipeline_v681_v682", fromlist=["run_bandit_comparator_episode"]).run_bandit_comparator_episode(
        1, "greedy", evaluation_contract=c, evaluation_method_id="method-a", execution_stage="confirmatory"),
    lambda c: __import__("aether_v6.voc_pipeline_v683_v684", fromlist=["run_voc_comparator_episode"]).run_voc_comparator_episode(
        None, 1, evaluation_contract=c, evaluation_method_id="method-a", execution_stage="confirmatory"),
    lambda c: __import__("aether_v6.bmps_pipeline_v691", fromlist=["run_bmps_full_pipeline"]).run_bmps_full_pipeline(
        context=None, evaluation_contract=c, evaluation_method_id="method-a", execution_stage="confirmatory"),
    lambda c: __import__("aether_v6.search_pipeline_v687_v688", fromlist=["run_bamcp_search_pipeline"]).run_bamcp_search_pipeline(
        None, None, 0, simulations=1, seed=1, evaluation_contract=c,
        evaluation_method_id="method-a", execution_stage="confirmatory"),
    lambda c: __import__("aether_v6.search_pipeline_v687_v688", fromlist=["run_uct_search_pipeline"]).run_uct_search_pipeline(
        None, None, 0, evaluation_contract=c, evaluation_method_id="method-a", execution_stage="confirmatory"),
    lambda c: __import__("aether_v6.advanced_baseline_pipeline_v692_v693", fromlist=["run_exact_dp_decision_pipeline"]).run_exact_dp_decision_pipeline(
        context=None, alpha=[], beta=[], cost=0.1, horizon=1, evaluation_contract=c,
        evaluation_method_id="method-a", execution_stage="confirmatory"),
    lambda c: __import__("aether_v6.advanced_baseline_pipeline_v692_v693", fromlist=["run_dqn_lifecycle_pipeline"]).run_dqn_lifecycle_pipeline(
        context=None, agent=None, cost=0.1, train_steps=1, test_episodes=1, evaluation_seed=1,
        evaluation_contract=c, evaluation_method_id="method-a", execution_stage="confirmatory"),
])
def test_direct_family_entrypoint_rejects_draft_confirmatory_before_other_work(call):
    with pytest.raises(ValueError, match="cannot authorize confirmatory"):
        call(_contract())
