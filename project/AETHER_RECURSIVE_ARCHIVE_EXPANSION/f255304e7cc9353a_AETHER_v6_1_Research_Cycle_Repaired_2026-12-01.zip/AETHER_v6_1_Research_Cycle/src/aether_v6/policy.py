"""AETHER's decomposition-guided meta-action selector (v6 prototype)."""
from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class MetaActionValue:
    name: str
    component: str  # 'rcomp' or 'evpi'
    expected_reduction: float
    cost: float

    @property
    def rate(self):
        return self.expected_reduction / self.cost


def choose_meta_action(
    actions,
    *,
    cost_price=1.0,
    evpi_cap=None,
    rcomp_cap=None,
):
    """Choose COMPUTE/PROBE/ACT from component-specific marginal reductions.

    Compute actions estimate reduction in R_comp; information actions estimate
    reduction in EVPI. Both reductions must be in the same utility units and
    costs must use the same declared resource unit. Negative/zero estimated
    reductions are never selected as discretionary actions.
    """
    if not math.isfinite(cost_price) or cost_price < 0:
        raise ValueError('cost_price must be finite and nonnegative')
    for cap in (evpi_cap, rcomp_cap):
        if cap is not None and (not math.isfinite(cap) or cap < 0):
            raise ValueError('component caps must be finite and nonnegative')

    best = None
    for action in actions:
        if not action.name:
            raise ValueError('action name must be non-empty')
        if action.component not in ('rcomp', 'evpi'):
            raise ValueError('component must be rcomp or evpi')
        if not math.isfinite(action.expected_reduction):
            raise ValueError('expected_reduction must be finite')
        if not math.isfinite(action.cost) or action.cost <= 0:
            raise ValueError('cost must be finite and strictly positive')

        cap = rcomp_cap if action.component == 'rcomp' else evpi_cap
        if cap is not None and action.expected_reduction > cap + 1e-12:
            raise ValueError(f'{action.component} reduction exceeds remaining component')
        if action.expected_reduction <= 0:
            continue
        if best is None or action.rate > best.rate:
            best = action

    if best is None or best.rate <= cost_price:
        return 'ACT', None
    return best.name, best
