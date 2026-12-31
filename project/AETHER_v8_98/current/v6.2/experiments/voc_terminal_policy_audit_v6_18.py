"""Deterministic development audit of Static/Dynamic VOC terminal rules.

This is a small mathematical counterexample, not a performance experiment.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from aether_v6.voc import GaussianBanditTree
from aether_v6.voc_experiment import bayes_terminal_root_values


def main() -> None:
    tree = GaussianBanditTree(
        [[0, 1], [2, 3]],
        [0.14582896, 0.11765300, 0.01136890, 0.21868519],
        [0.13388088, 0.53008713, 0.12363575, 0.19407583],
        0.2,
    )
    static = tree.static_root_values()
    dynamic = bayes_terminal_root_values(tree)
    payload = {
        "classification": "development mathematical counterexample; not a performance experiment",
        "groups": [list(g) for g in tree.groups],
        "posterior_means": tree.mu.tolist(),
        "posterior_variances": tree.var.tolist(),
        "static_phi_values": static.tolist(),
        "dynamic_psi_values": dynamic.tolist(),
        "static_phi_selected_root": int(np.argmax(static)),
        "dynamic_psi_selected_root": int(np.argmax(dynamic)),
        "common_bayes_expected_max_selected_root": int(np.argmax(dynamic)),
        "interpretation": "Static phi and Dynamic psi can select different root actions; report method-native decisions and realized simple regret, plus common expected-max sensitivity separately."
    }
    out = Path(__file__).resolve().parents[1] / "results" / "dev" / "voc_terminal_policy_audit_v6_18.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
