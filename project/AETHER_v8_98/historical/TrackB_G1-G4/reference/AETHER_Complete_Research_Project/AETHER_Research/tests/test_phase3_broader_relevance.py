from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_p3_broader_relevance_results_are_development_only_and_traceable():
    path = ROOT / "results/phase3/P3_BROADER_RELEVANCE_RESULTS.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["seed_role"] == "development_only"
    assert data["test_seeds_used"] is False
    assert data["trajectory"]["overall"]["paired_episodes"] == 360
    assert data["state_conditional"]["policy_state_cells"] == 96
    assert data["state_conditional"]["action_disagreement_cells"] > 0
    assert data["state_conditional"]["all_action_disagreement_cells_positive"] is True
    # Identical-action cells are reported as ties, not hidden as successes.
    assert data["state_conditional"]["nonpositive_cells"] > 0
