import numpy as np
import pytest
from aether_v6.voc import GaussianBanditTree


def test_finite_sample_negative_voc_is_not_clipped():
    # Population one-step VOC is nonnegative; this finite MC realization is
    # negative. Preserve it so downstream diagnostics can see sampling error.
    tree=GaussianBanditTree([[0],[1]],[1.,0.],[1.,1.],1.)
    value=tree.voc(0,'static',samples=2,seed=0)
    assert value < 0


def test_voc_diagnostics_report_replicate_uncertainty():
    tree=GaussianBanditTree([[0,1],[2,3]],[0.,0.,0.,0.],
                            [.2,.2,.2,.2],.1)
    out=tree.voc_diagnostics(0,'dynamic',samples=256,replicates=4,seed=3)
    assert out['replicates']==4
    assert out['samples_per_replicate']==256
    assert len(out['raw_estimates'])==4
    assert out['standard_error']>=0


def test_fixed_budget_and_paper_style_stopping_are_explicit():
    # Very high observation cost makes the noisy VOC negative with this seed.
    tree=GaussianBanditTree([[0],[1]],[1.,0.],[1.,1.],1.)
    fixed=tree.run(3,'static',samples=2,seed=0,stop_on_nonpositive=False)
    assert len(fixed['selected'])==3
    tree2=GaussianBanditTree([[0],[1]],[1.,0.],[1.,1.],1.)
    stopped=tree2.run(3,'static',samples=2,seed=0,stop_on_nonpositive=True)
    assert len(stopped['selected'])==0
    assert stopped['stopped_nonpositive'] is True


def test_invalid_voc_replicate_count_rejected():
    tree=GaussianBanditTree([[0],[1]],[0.,0.],[1.,1.],1.)
    with pytest.raises(ValueError):
        tree.voc_diagnostics(0,'static',replicates=1)


def test_run_reports_actual_computation_count_and_stopping_reason():
    tree = GaussianBanditTree([[0], [1]], [1., 0.], [1., 1.], 1.)
    stopped = tree.run(3, 'static', samples=2, seed=0, stop_on_nonpositive=True)
    assert stopped['computations_used'] == len(stopped['selected']) == 0
    assert stopped['computation_budget'] == 3
    assert stopped['stopped_nonpositive'] is True
    assert stopped['budget_exhausted'] is False
    assert stopped['stop_score'] <= 0

    fixed_tree = GaussianBanditTree([[0], [1]], [1., 0.], [1., 1.], 1.)
    fixed = fixed_tree.run(3, 'static', samples=2, seed=0, stop_on_nonpositive=False)
    assert fixed['computations_used'] == 3
    assert fixed['budget_exhausted'] is True
    assert fixed['stopped_nonpositive'] is False


def test_run_rejects_negative_or_noninteger_budget():
    tree = GaussianBanditTree([[0], [1]], [0., 0.], [1., 1.], 1.)
    with pytest.raises(ValueError):
        tree.run(-1)
    with pytest.raises(ValueError):
        tree.run(1.5)


def test_paper_all_zero_stopping_requires_deterministic_reference():
    tree = GaussianBanditTree([[0]], [0.2], [0.4], 0.1)
    with pytest.raises(ValueError):
        tree.run(4, 'static', stop_rule='all_zero', score_backend='mc')
    result = tree.run(4, 'static', stop_rule='all_zero', score_backend='quadrature')
    assert result['computations_used'] == 0
    assert result['stopped_all_zero'] is True
    assert result['stop_rule'] == 'all_zero'
    assert result['stop_score'] <= 1e-9


def test_nonpositive_mc_rule_is_explicitly_labelled_heuristic():
    tree = GaussianBanditTree([[0], [1]], [1., 0.], [1., 1.], 1.)
    result = tree.run(3, 'static', samples=2, seed=0,
                      stop_rule='nonpositive_mc', score_backend='mc')
    assert result['stop_rule'] == 'nonpositive_mc'
    assert result['stopped_nonpositive'] is True
    assert result['stopped_all_zero'] is False
