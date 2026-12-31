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
