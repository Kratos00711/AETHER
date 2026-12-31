import numpy as np
import pytest
from aether_v6.estimators import estimate_evpi, estimate_rcomp, estimate_total_regret, estimate_marginal_reduction

def test_decomposition_estimators_close():
    q=np.array([[1.,0.],[0.,1.]])
    chosen=[0,0]
    evpi=estimate_evpi(q); rc=estimate_rcomp(q,chosen); rt=estimate_total_regret(q,chosen)
    assert evpi==pytest.approx(.5)
    assert rc==pytest.approx(0.)
    assert rt==pytest.approx(evpi+rc)

def test_compute_and_probe_marginal_reductions_are_component_specific():
    assert estimate_marginal_reduction(.5,[.3,.2],component='evpi')==pytest.approx(.25)
    assert estimate_marginal_reduction(.4,[.2,.1],component='rcomp')==pytest.approx(.25)


def test_rcomp_and_total_regret_validate_independent_evaluation_rows():
    import numpy as np
    import pytest
    from aether_v6.estimators import estimate_rcomp, estimate_total_regret
    q = np.array([[1.0, 0.0], [0.0, 1.0], [0.8, 0.2]])
    assert np.isfinite(estimate_rcomp(q, [0, 1, 0]))
    assert np.isfinite(estimate_total_regret(q, [0, 1, 0]))
    with pytest.raises(ValueError):
        estimate_rcomp(q, [0, 1])
    with pytest.raises(ValueError):
        estimate_total_regret(q, [0, 1, 2])


def test_marginal_reduction_rejects_nonfinite_before():
    import numpy as np
    import pytest
    from aether_v6.estimators import estimate_marginal_reduction
    with pytest.raises(ValueError):
        estimate_marginal_reduction(float('nan'), [0.1, 0.2], component='rcomp')
