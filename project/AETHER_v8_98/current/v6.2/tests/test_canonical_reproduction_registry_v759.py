from aether_v6.canonical_reproduction_registry_v759 import REGISTRY, validate_registry


def test_reproduction_registry_separates_source_facts_from_aether_state():
    assert validate_registry()
    bmps = next(x for x in REGISTRY["comparators"] if x["id"] == "BMPS")
    assert bmps["source_reported"]["training"] == {"bo_iterations": 10, "episodes_per_iteration": 1000}
    assert bmps["source_reported"]["shortlist"]["best_weight_vectors"] == 5
    assert bmps["source_reported"]["shortlist"]["per_candidate_vs_pooled_allocation"].startswith("not_explicitly")


def test_sezener_bandit_tree_source_coverage_is_exactly_labelled():
    voc = next(x for x in REGISTRY["comparators"] if x["id"] == "VOC_STATIC_DYNAMIC")
    assert voc["source_reported"]["bandit_tree"]["depth"] == 7
    assert voc["source_reported"]["bandit_tree"]["arms"] == 128
    assert voc["source_reported"]["bandit_tree"]["requested_transition_probability"] == 0.75
    assert voc["source_reported"]["dynamic_voc_on_stochastic_bandit_tree"].startswith("not implemented")


def test_bamcp_arena_reference_is_not_mislabeled_as_paper_domain_replication():
    bamcp = next(x for x in REGISTRY["comparators"] if x["id"] == "BAMCP")
    assert bamcp["aether_current"]["paper_domains"].startswith("Double-loop domain and prior implemented")
    assert "Grid5" in bamcp["aether_current"]["paper_domains"]
    assert "Dearden Maze" in bamcp["aether_current"]["paper_domains"]
    assert bamcp["eligibility"] == "DEVELOPMENT_ONLY"


def test_all_comparator_families_remain_development_only():
    assert all(x["eligibility"] == "DEVELOPMENT_ONLY" for x in REGISTRY["comparators"])
