"""AETHER's decomposition-guided meta-action selector (v6 prototype)."""
from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class MetaActionValue:
    name: str
    component: str  # 'rcomp' or 'evpi'
    expected_reduction: float
    cost: float
    @property
    def rate(self):
        return self.expected_reduction/self.cost if self.cost>0 else float('inf')

def choose_meta_action(actions,*,cost_price=1.0,evpi_cap=None):
    """Choose compute/probe/stop using component-specific marginal reductions.

    Compute actions must estimate expected reduction in R_comp; information
    actions must estimate expected reduction in EVPI. This keeps the two
    components separate and avoids the degenerate CRR multiplier.
    """
    best=None
    for a in actions:
        if a.component not in ('rcomp','evpi'):
            raise ValueError('component must be rcomp or evpi')
        if a.cost<=0:
            raise ValueError('cost must be strictly positive; include measured CPU cost')
        if a.component=='evpi' and evpi_cap is not None and a.expected_reduction>evpi_cap+1e-12:
            raise ValueError('EVPI reduction cannot exceed remaining EVPI')
        if best is None or a.rate>best.rate: best=a
    if best is None or best.rate<=cost_price:
        return 'ACT',None
    return best.name,best
