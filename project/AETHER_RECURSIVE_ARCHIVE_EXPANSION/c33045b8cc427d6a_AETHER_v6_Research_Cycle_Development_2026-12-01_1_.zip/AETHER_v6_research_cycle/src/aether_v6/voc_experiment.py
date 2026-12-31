from __future__ import annotations
import numpy as np
from .voc import GaussianBanditTree,run_uct

def _tree(seed):
    rng=np.random.default_rng(seed)
    groups=[[0,1,2,3],[4,5,6,7]]
    # Correlated value structures intentionally omitted in this first independent-arm pilot.
    means=rng.normal(0,.15,8); variances=np.full(8,.5)
    return GaussianBanditTree(groups,means,variances,.2)

def run_voc_pilot(seeds,budget=16,samples=2500):
    rows=[]
    for seed in seeds:
        for method in ('static','dynamic','uct','random'):
            tree=_tree(seed)
            if method in ('static','dynamic'):
                tree.run(budget,kind=method,samples=samples,seed=seed^0x1234)
            elif method=='uct': run_uct(tree,budget,seed=seed^0x5678)
            else:
                rng=np.random.default_rng(seed^0x9ABC)
                for _ in range(budget):
                    leaf=int(rng.integers(0,8)); y=tree.posterior_predictive(leaf,rng); tree.observe(leaf,y)
            # Objective simple regret is evaluated against the latent leaf values.
            # In this synthetic generator, latent leaf values are represented by the
            # pre-observation prior draw retained in the root seed; re-create it.
            truth=np.random.default_rng(seed).normal(0,.15,8)
            root_true=[max(truth[g]) for g in ([0,1,2,3],[4,5,6,7])]
            selected=int(np.argmax(tree.static_root_values()))
            regret=max(root_true)-root_true[selected]
            rows.append({'seed':int(seed),'method':method,'simple_regret':float(regret),
                         'selected_root':selected,'leaf_visits':tree.n.tolist()})
    return rows
