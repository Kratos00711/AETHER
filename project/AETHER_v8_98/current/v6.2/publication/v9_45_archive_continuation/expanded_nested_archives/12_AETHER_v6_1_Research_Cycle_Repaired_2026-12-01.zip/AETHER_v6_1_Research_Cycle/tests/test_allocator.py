import pytest
from aether_v6.allocator import MarginalTask,allocate_shared_budget

def test_allocator_uses_absolute_rcomp_marginals_and_floor():
    tasks={'a':[MarginalTask('a','rcomp',.4,.1),MarginalTask('a','rcomp',.1,.1)],
           'b':[MarginalTask('b','rcomp',.3,.1),MarginalTask('b','rcomp',.2,.1)]}
    out=allocate_shared_budget(tasks,.3,min_share=1)
    assert sum(out['allocation'].values())==3
    assert out['spent_budget']<=.3+1e-12
    assert out['allocation']['a']>=1 and out['allocation']['b']>=1
    assert out['chosen'][0].project_id=='a'

def test_allocator_rejects_crr_or_non_rcomp_input():
    with pytest.raises(ValueError): allocate_shared_budget({'a':[MarginalTask('a','evpi',.1,.1)]},1)


def test_minimum_share_never_allocates_expired_task():
    tasks = {
        "a": [MarginalTask("a", "rcomp", .5, .1, deadline=0.5)],
        "b": [MarginalTask("b", "rcomp", .2, .1, deadline=2.0)],
    }
    out = allocate_shared_budget(tasks, .2, min_share=1, now=1.0)
    assert out["allocation"] == {"a": 0, "b": 1}
    assert all(task.project_id != "a" for task in out["chosen"])


def test_allocator_stops_when_remaining_marginals_are_nonpositive():
    tasks = {"a": [MarginalTask("a", "rcomp", -.1, .1)]}
    out = allocate_shared_budget(tasks, 1.0)
    assert out["allocation"]["a"] == 0
    assert out["spent_budget"] == 0


def test_allocator_rejects_nonfinite_task_values():
    with pytest.raises(ValueError):
        allocate_shared_budget({"a": [MarginalTask("a", "rcomp", float("nan"), .1)]}, 1.0)
