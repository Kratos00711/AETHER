import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "experiments" / "BBRL_PAPER_PROTOCOL_v894.json"

def test_six_script_faithful_experiment_conditions():
    p = json.loads(MANIFEST.read_text())
    e = p["experiment_protocol"]
    assert len(e["test_distributions"]) == 3
    assert e["conditions"] == ["accurate", "inaccurate"]
    assert e["mdps_per_experiment"] == 500
    assert e["trajectories_per_mdp"] == 1
    assert e["discount_factor"] == 0.95
    assert e["horizon_limit_steps"] == 250

def test_reference_run_options_and_seed_boundary():
    p = json.loads(MANIFEST.read_text())
    o = p["experiment_protocol"]["run_options"]
    assert o["n_threads"] == 1 and o["compress_output"] is True
    assert o["safe_simulations"]["status"] == "SCRIPT_WIRING_MISMATCH"
    assert o["safe_simulations"]["effective_in_checked_in_makeInit_output"] is False
    assert o["refresh_frequency_seconds"] == 60 and o["backup_frequency_seconds"] == 900
    assert p["experiment_protocol"]["seed"]["value"] is None
    assert "OMITTED" in p["experiment_protocol"]["seed"]["status"]

def test_paper_core_excludes_post_paper_ann_extension():
    p = json.loads(MANIFEST.read_text())
    assert p["agents"]["ANNAgent"]["paper_core"] is False
    assert p["agents"]["BFS3Agent"]["C"] == [2, 5, 10, 15]
    assert p["agents"]["BAMCPAgent"]["D"] == [15, 25, 50]

def test_protocol_discrepancies_remain_open_and_explicit():
    p = json.loads(MANIFEST.read_text())
    gaps = {g["id"]: g for g in p["reproduction_gaps"]}
    assert gaps["GAP-01"]["status"] == "OPEN"
    assert gaps["GAP-02"]["status"] == "OPEN"
    assert gaps["GAP-03"]["status"] == "RESOLVED_CARDINALITY_ONLY"
    assert gaps["GAP-04"]["status"] == "RESOLVED_SCOPE"


def test_controlled_formula_sets_match_paper_cardinalities():
    base = PROJECT_ROOT / "external_evidence" / "BBRL" / "formula_generation_v894" / "data" / "formula_sets"
    for name, expected in {"F2": 12, "F3": 43, "F4": 226, "F5": 1210}.items():
        lines = (base / f"{name}.dat").read_text().splitlines()
        assert int(lines[4]) == expected
        assert len(lines) - 5 == expected

def test_native_multi_mdp_reward_alignment_parser():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from parse_bbrl_result_v894 import parse_experiment
    result = PROJECT_ROOT / "external_evidence" / "BBRL" / "native_pilot_v894" / "multi_mdp_alignment" / "data" / "results" / "v894-GC-multi.dat"
    parsed = parse_experiment(result)
    assert parsed["mdp_count"] == parsed["rlist_count"] == parsed["next_mdp"] == 3
    assert parsed["reward_lengths"] == [250, 250, 250]
    assert parsed["save_trajectories"] is False


def test_safe_simulation_flag_is_consumed_at_experiment_creation():
    source = PROJECT_ROOT / "external_evidence" / "BBRL" / "BBRL-master" / "src" / "main.cpp"
    text = source.read_text()
    new_start = text.index("void newExperiment(int argc, char* argv[]) throw (parsing::ParsingException)\n{")
    run_start = text.index("void runExperiment(int argc, char* argv[]) throw (AgentException,", new_start)
    new_exp = text[new_start:run_start]
    run_exp = text[run_start:text.index("void mdpDistribGen(int argc, char* argv[])", run_start)]
    assert 'parsing::hasFlag(argc, argv, "--safe_simulations")' in new_exp
    assert 'parsing::hasFlag(argc, argv, "--safe_simulations")' not in run_exp


def test_corrected_safe_three_mdp_pilot_is_serialized_as_safe():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from parse_bbrl_result_v894 import parse_experiment
    result = PROJECT_ROOT / "external_evidence" / "BBRL" / "native_pilot_v894" / "safe_simulation_corrected" / "multi" / "data" / "results" / "v894-GC-multi-safe.dat"
    parsed = parse_experiment(result)
    assert parsed["safe_simulations"] is True
    assert parsed["mdp_count"] == parsed["rlist_count"] == 3
    assert parsed["reward_lengths"] == [250, 250, 250]
