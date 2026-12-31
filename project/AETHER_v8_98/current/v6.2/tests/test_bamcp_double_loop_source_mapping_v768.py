from tools.audit_bamcp_double_loop_v768 import audit
from aether_v6.bamcp_double_loop_v764 import fixed_loop_discounted_value, fixed_loop_undiscounted_return


def test_independent_source_mapping_audit_passes_all_rows_and_reward_prior_checks():
    result = audit()
    assert result["status"] == "PASS"
    assert all(result["checks"].values())
    assert len(result["state_action_rows"]) == 18


def test_fixed_loop_returns_match_1000_step_source_horizon():
    assert fixed_loop_undiscounted_return(0, steps=1000) == 200
    assert fixed_loop_undiscounted_return(1, steps=1000) == 400
    assert fixed_loop_discounted_value(1) > fixed_loop_discounted_value(0)
