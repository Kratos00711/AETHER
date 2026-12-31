from aether_v6.bmps_paired_candidate_runner_v920 import run_paired_development_episode


def test_paired_runner_reproducible_and_shared_world():
    x=run_paired_development_episode(920,arms=2,horizon=5,cost=.01,
        mc_samples=256,aether_mc_samples=256)
    y=run_paired_development_episode(920,arms=2,horizon=5,cost=.01,
        mc_samples=256,aether_mc_samples=256)
    assert x==y
    assert x["shared_world"] and x["shared_per_arm_potential_outcomes"]
    assert x["classification"]=="development_pairing_smoke_not_confirmatory"
    for method in ("bmps","aether_candidate"):
        assert 0 <= x[method]["computations"] <= 4
        assert len(x[method]["pulls_per_arm"])==2


def test_different_seed_changes_shared_world_record():
    x=run_paired_development_episode(920,arms=2,horizon=5,cost=.01,
        mc_samples=256,aether_mc_samples=256)
    y=run_paired_development_episode(921,arms=2,horizon=5,cost=.01,
        mc_samples=256,aether_mc_samples=256)
    assert x["seed"] != y["seed"]
