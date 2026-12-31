"""Independent source-to-code transition/reward/prior audit for Double-loop."""
from __future__ import annotations
import json
from pathlib import Path

from aether_v6.bamcp_double_loop_v764 import (
    ACTION_A, ACTION_B, DIRICHLET_COMPONENT_ALPHA, DISCOUNT,
    ENVIRONMENT_STEPS, STATE_COUNT, dirichlet_parameters,
    fixed_loop_discounted_value, fixed_loop_undiscounted_return,
    initial_transition_counts, transition_reward, true_step,
)

# Independently transcribed expected graph from Guez et al. (2013), Figure 9(a).
EXPECTED = (
    ((1, 0.0), (5, 0.0)),
    ((2, 0.0), (2, 0.0)),
    ((3, 0.0), (3, 0.0)),
    ((4, 0.0), (4, 0.0)),
    ((0, 1.0), (0, 1.0)),
    ((0, 0.0), (6, 0.0)),
    ((0, 0.0), (7, 0.0)),
    ((0, 0.0), (8, 0.0)),
    ((0, 2.0), (0, 2.0)),
)


def audit() -> dict:
    mismatches = []
    rows = []
    for state in range(STATE_COUNT):
        for action in (ACTION_A, ACTION_B):
            observed = true_step(state, action)
            expected = EXPECTED[state][action]
            if observed != expected:
                mismatches.append({"state": state, "action": action,
                                   "expected": expected, "observed": observed})
            rows.append({"state": state, "action": "a" if action == 0 else "b",
                         "next_state": observed[0], "reward": observed[1]})
    prior = dirichlet_parameters(initial_transition_counts())
    prior_ok = all(x == 1 / 9 for s in prior for row in s for x in row)
    # Check known state-action rewards even when the sampled successor differs.
    reward_checks = all(transition_reward(4, a, n) == 1.0
                        and transition_reward(8, a, n) == 2.0
                        for a in (0, 1) for n in range(9))
    right_1000 = fixed_loop_undiscounted_return(ACTION_A, steps=ENVIRONMENT_STEPS)
    left_1000 = fixed_loop_undiscounted_return(ACTION_B, steps=ENVIRONMENT_STEPS)
    expected_right_value = DISCOUNT ** 4 / (1 - DISCOUNT ** 5)
    expected_left_value = 2 * DISCOUNT ** 4 / (1 - DISCOUNT ** 5)
    value_ok = abs(fixed_loop_discounted_value(ACTION_A) - expected_right_value) < 1e-12 and abs(
        fixed_loop_discounted_value(ACTION_B) - expected_left_value) < 1e-12
    return {
        "schema": "aether.bamcp-double-loop-source-mapping-audit.v1",
        "classification": "DEVELOPMENT_SOURCE_MAPPING_AUDIT_NOT_CONFIRMATORY",
        "source": "Guez, Silver & Dayan (2013), JAIR 48, Figure 9(a), pp. 866-867; Strens (1999), Figure 4.3 and Section 4.10",
        "source_urls": [
            "https://www.gatsby.ucl.ac.uk/~aguez/files/guez_jair2013.pdf",
            "https://citeseerx.ist.psu.edu/document?doi=f8cf3870c90c87176e62d5313e4a6b8b274b4e47&repid=rep1&type=pdf",
        ],
        "state_action_rows": rows,
        "checks": {
            "all_18_transition_rows_match_independent_literal": not mismatches,
            "symmetric_dirichlet_component_alpha_is_one_ninth": prior_ok,
            "known_R_s_a_rewards_independent_of_sampled_successor": reward_checks,
            "1000_step_fixed_policy_returns_right_200_left_400": right_1000 == 200 and left_1000 == 400,
            "discounted_fixed_loop_values_match_geometric_series": value_ok,
        },
        "mismatches": mismatches,
        "prior": {"component_alpha": DIRICHLET_COMPONENT_ALPHA,
                  "components_per_row": STATE_COUNT,
                  "total_concentration": 1.0},
        "fixed_policy_checks": {"right_loop_1000_step_return": right_1000,
                                 "left_loop_1000_step_return": left_1000,
                                 "right_loop_discounted_value": fixed_loop_discounted_value(ACTION_A),
                                 "left_loop_discounted_value": fixed_loop_discounted_value(ACTION_B)},
        "status": "PASS" if not mismatches and prior_ok and reward_checks and right_1000 == 200 and left_1000 == 400 and value_ok else "FAIL",
        "limitations": ["This audit validates the encoded task and prior, not the full BAMCP policy or empirical result.",
                        "Reward and prior semantics still require author-code parity review."],
    }


if __name__ == "__main__":
    result = audit()
    out = Path(__file__).resolve().parents[1] / "diagnostics" / "BAMCP_DOUBLE_LOOP_SOURCE_MAPPING_AUDIT_v768.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "checks": result["checks"]}, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)
