from aether_v4.allocator import (
    make_root, equal_split_completed, dynamic_completed, oracle_completed,
    normalized_return, diagnostic_counts, AllocationRoot, PublicAllocationState,
)


def test_budget_conservation_and_completion_counts():
    root = make_root(12345)
    assert equal_split_completed(4, 10) == (0, 1)
    assert len(dynamic_completed(root.public_view(), 10)) == 3
    assert len(oracle_completed(root, 10)) == 3


def test_dynamic_uses_public_screen_only():
    a = make_root(7)
    b = make_root(7)
    assert dynamic_completed(a.public_view(), 10) == dynamic_completed(b.public_view(), 10)
    # A completed set must be a valid project subset.
    assert set(dynamic_completed(a.public_view(), 10)).issubset(set(range(4)))


def test_completing_project_improves_terminal_accuracy():
    root = make_root(1)
    base = normalized_return(root, ())
    full = normalized_return(root, (0, 1, 2, 3))
    assert full >= base


def test_equal_split_uses_full_query_budget():
    root = make_root(9)
    counts = diagnostic_counts(root, equal_split_completed(4, 10), 10)
    assert counts == (2, 2, 1, 1)
    assert sum(counts) + 4 == 10


def test_dynamic_policy_signal_weight_endpoints():
    root = make_root(11)
    assert dynamic_completed(root.public_view(), 10, signal_weight=0.0) == (3, 1, 0)
    assert len(dynamic_completed(root.public_view(), 10, signal_weight=1.0)) == 3


def test_planner_api_cannot_access_latent_quality():
    public = PublicAllocationState((True, False, True, False), (1.0, 1.1, 0.9, 1.2))
    latent_a = AllocationRoot((True, True, False, False), public.screen_positive, public.stakes)
    latent_b = AllocationRoot((False, False, True, True), public.screen_positive, public.stakes)
    assert dynamic_completed(latent_a.public_view(), 10) == dynamic_completed(latent_b.public_view(), 10)


def test_diagnostic_environment_executes_terminal_decisions_deterministically():
    from aether_v4.allocator import diagnostic_step_work
    root = make_root(101)
    counts = (2, 2, 1, 1)
    first = diagnostic_step_work(root, counts, 456)
    second = diagnostic_step_work(root, counts, 456)
    assert first == second
    checksum, realized_return = first
    assert isinstance(checksum, int)
    assert 0.0 <= realized_return <= 1.0
