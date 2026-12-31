"""Static/Dynamic VOC-greedy for Gaussian bandit-tree metareasoning.

Implements the core Sezener & Dayan (2020) definitions for a deterministic
root-to-leaf tree with independent Gaussian leaf values and Gaussian noisy
leaf computations. Static values back up posterior means; dynamic values back
up the posterior expected maximum at each subtree. Dynamic expectation is
Monte Carlo approximated and its MC error must be reported.
"""
from __future__ import annotations
import numpy as np

class GaussianBanditTree:
    def __init__(self, groups, means, variances, noise_variance):
        self.groups=tuple(tuple(g) for g in groups)
        self.mu=np.asarray(means,float).copy(); self.var=np.asarray(variances,float).copy()
        self.noise=float(noise_variance)
        if self.mu.ndim!=1 or self.var.shape!=self.mu.shape or np.any(self.var<=0) or self.noise<=0:
            raise ValueError('positive Gaussian variances and matching leaf vectors required')
        flat=[i for g in self.groups for i in g]
        if sorted(flat)!=list(range(len(self.mu))): raise ValueError('groups must partition leaf indices')
        self.n=np.zeros(len(self.mu),dtype=int)
    def posterior_predictive(self,leaf,rng):
        return float(rng.normal(self.mu[leaf],np.sqrt(self.var[leaf]+self.noise)))
    def observe(self,leaf,y):
        v=self.var[leaf]; n=self.noise
        self.mu[leaf]=(n*self.mu[leaf]+v*y)/(v+n)
        self.var[leaf]=v*n/(v+n); self.n[leaf]+=1
    def static_root_values(self):
        return np.array([max(self.mu[list(g)]) for g in self.groups])
    def dynamic_root_values(self,*,samples=12000,seed=0):
        rng=np.random.default_rng(seed); vals=[]
        for g in self.groups:
            idx=list(g); draw=rng.normal(self.mu[idx],np.sqrt(self.var[idx]),size=(samples,len(idx)))
            vals.append(draw.max(axis=1).mean())
        return np.asarray(vals)
    def voc(self, leaf, kind='static', *, samples=12000, seed=0):
        """Estimate one-step VOC with vectorized outer/inner Monte Carlo.

        Only the root group containing ``leaf`` changes after this computation;
        the other group's posterior value is constant. This avoids the
        previous Python-level nested loop while preserving the nested
        expectation required by Dynamic VOC.
        """
        if kind not in ('static', 'dynamic'):
            raise ValueError('kind must be static or dynamic')
        if leaf not in range(len(self.mu)):
            raise IndexError('leaf index out of range')
        samples = int(samples)
        if samples < 2:
            raise ValueError('samples must be at least 2')

        outer_rng = np.random.default_rng(seed)
        before = (
            self.static_root_values()
            if kind == 'static'
            else self.dynamic_root_values(samples=samples, seed=seed ^ 0xD1A6)
        )
        base = float(np.max(before))
        group_index = next(i for i, g in enumerate(self.groups) if leaf in g)
        group = np.asarray(self.groups[group_index], dtype=int)
        # The tree may have any number of root groups. The value of all
        # unaffected groups is their maximum, not a hard-coded second group.
        other_values = np.delete(before, group_index)
        other_value = float(np.max(other_values)) if other_values.size else -np.inf
        local_index = int(np.flatnonzero(group == leaf)[0])

        prior_var = float(self.var[leaf])
        noise_var = self.noise
        post_var = prior_var * noise_var / (prior_var + noise_var)
        gain = prior_var / (prior_var + noise_var)
        observations = outer_rng.normal(
            self.mu[leaf], np.sqrt(prior_var + noise_var), size=samples
        )
        post_mu = self.mu[leaf] + gain * (observations - self.mu[leaf])

        if kind == 'static':
            group_values = np.broadcast_to(
                self.mu[group], (samples, len(group))
            ).copy()
            group_values[:, local_index] = post_mu
            changed_group_value = np.max(group_values, axis=1)
        else:
            # Nested MC estimates E[max leaf Q | candidate observation].
            inner_samples = max(256, min(2048, samples))
            inner_rng = np.random.default_rng(seed ^ 0x51A71C)
            # Bound peak memory independently of the requested outer sample
            # count. A full (samples, inner_samples, group_size) tensor can
            # exceed several hundred MB at the default 12k x 2,048 setting.
            outer_batch_size = 256
            changed_group_value = np.empty(samples, dtype=float)
            base_loc = self.mu[group]
            base_scale = np.sqrt(self.var[group])
            for start in range(0, samples, outer_batch_size):
                stop = min(samples, start + outer_batch_size)
                batch = stop - start
                loc = np.broadcast_to(
                    base_loc, (batch, inner_samples, len(group))
                ).copy()
                scale = np.broadcast_to(
                    base_scale, (batch, inner_samples, len(group))
                ).copy()
                loc[:, :, local_index] = post_mu[start:stop, None]
                scale[:, :, local_index] = np.sqrt(post_var)
                draws = inner_rng.normal(loc=loc, scale=scale)
                changed_group_value[start:stop] = np.max(draws, axis=2).mean(axis=1)

        after_best = np.maximum(changed_group_value, other_value)
        estimate = float(np.mean(after_best - base))
        # The population VOC is nonnegative under the model, but a finite
        # Monte Carlo estimate can be negative. Preserve that raw estimate:
        # clipping would create upward bias near zero and conceal MC error.
        return estimate

    def choose_computation(self,kind='static',*,samples=12000,seed=0):
        scores=[self.voc(i,kind,samples=samples,seed=seed+i*7919) for i in range(len(self.mu))]
        i=int(np.argmax(scores)); return i,np.asarray(scores)
    def voc_diagnostics(self,leaf,kind='static',*,samples=12000,replicates=8,seed=0):
        """Independent-replicate MC error diagnostic for a one-step VOC estimate.

        The reported standard error captures variability across complete
        nested estimators, including inner dynamic-value Monte Carlo.
        """
        if not isinstance(replicates,(int,np.integer)) or replicates<2:
            raise ValueError('replicates must be an integer >= 2')
        estimates=np.asarray([
            self.voc(leaf,kind,samples=samples,seed=seed+r*104729)
            for r in range(replicates)
        ],dtype=float)
        return {'estimate':float(estimates.mean()),
                'standard_error':float(estimates.std(ddof=1)/np.sqrt(replicates)),
                'replicates':int(replicates),'samples_per_replicate':int(samples),
                'raw_estimates':estimates.tolist()}

    def run(self,budget,kind='static',*,samples=12000,seed=0,
            stop_on_nonpositive=False,stop_rule=None,score_backend='mc',
            zero_tolerance=1e-9):
        """Run VOC-greedy with explicit stopping and scoring semantics.

        ``stop_rule='all_zero'`` implements the paper's mathematical stopping
        condition (all candidate VOCs are zero) and therefore requires the
        deterministic quadrature backend in this restricted Gaussian model.
        ``stop_rule='nonpositive_mc'`` is a noisy development heuristic, not a
        faithful test of the paper's all-zero condition. The legacy boolean is
        retained as an alias for that heuristic.
        """
        if not isinstance(budget, (int, np.integer)) or budget < 0:
            raise ValueError('budget must be a nonnegative integer')
        if stop_rule is None:
            stop_rule = 'nonpositive_mc' if stop_on_nonpositive else 'fixed'
        if stop_rule not in ('fixed', 'all_zero', 'nonpositive_mc'):
            raise ValueError("stop_rule must be 'fixed', 'all_zero', or 'nonpositive_mc'")
        if score_backend not in ('mc', 'quadrature'):
            raise ValueError("score_backend must be 'mc' or 'quadrature'")
        if stop_rule == 'all_zero' and score_backend != 'quadrature':
            raise ValueError("all_zero stopping requires score_backend='quadrature'")
        if not np.isfinite(zero_tolerance) or zero_tolerance < 0:
            raise ValueError('zero_tolerance must be finite and nonnegative')

        from .voc_reference import voc_quadrature_reference
        rng=np.random.default_rng(seed); selected=[]; stopped=False; stop_score=None
        for t in range(budget):
            if score_backend == 'quadrature':
                scores=np.asarray([
                    voc_quadrature_reference(self.groups, self.mu, self.var,
                                             self.noise, leaf, kind=kind)
                    for leaf in range(len(self.mu))
                ], dtype=float)
                leaf=int(np.argmax(scores))
            else:
                leaf,scores=self.choose_computation(kind,samples=samples,seed=seed+t*104729)
            best=float(scores[leaf])
            if stop_rule == 'all_zero' and np.all(np.abs(scores) <= zero_tolerance):
                stopped=True; stop_score=float(np.max(np.abs(scores))); break
            if stop_rule == 'nonpositive_mc' and best <= 0:
                stopped=True; stop_score=best; break
            y=self.posterior_predictive(leaf,rng); self.observe(leaf,y)
            selected.append((leaf,float(y),best))
        return {'selected':selected,'stopped':stopped,
                'stopped_nonpositive': stopped and stop_rule == 'nonpositive_mc',
                'stopped_all_zero': stopped and stop_rule == 'all_zero',
                'stop_rule':stop_rule,'score_backend':score_backend,
                'stop_score':stop_score,'computations_used':len(selected),
                'computation_budget':int(budget),
                'budget_exhausted':len(selected)==int(budget),
                'root_values':self.static_root_values().tolist(),
                'dynamic_root_values':self.dynamic_root_values(samples=max(20000, samples), seed=seed ^ 0xD1A6).tolist(),
                'posterior_means':self.mu.tolist(),'posterior_variances':self.var.tolist()}

def run_hierarchical_ucb(tree:GaussianBanditTree,budget:int,*,exploration=1.4,seed=0):
    """Development-only hierarchical UCB heuristic for the restricted tree.

    This is NOT canonical UCT/MCTS: it applies UCB at the root-group level,
    then a posterior-mean/UCB score among leaves in the selected group. The
    model has no general state-transition graph, child-state UCT trees, or
    rollout closure. Keep it labelled ``hierarchical_ucb`` in all results.
    """
    rng=np.random.default_rng(seed); group_n=np.zeros(len(tree.groups),int); group_sum=np.zeros(len(tree.groups)); leaf_n=np.zeros(len(tree.mu),int); selected=[]
    for t in range(budget):
        unvisited=np.flatnonzero(group_n==0)
        if len(unvisited): g=int(unvisited[0])
        else:
            scores=group_sum/group_n+exploration*np.sqrt(np.log(t+1)/group_n)
            g=int(np.argmax(scores))
        leaves=list(tree.groups[g]); unvisited_l=[i for i in leaves if leaf_n[i]==0]
        if unvisited_l: leaf=unvisited_l[0]
        else:
            # Leaf-level UCB scores use posterior means as plug-in value estimates.
            leaf=int(max(leaves,key=lambda i:(tree.mu[i]+exploration*np.sqrt(np.log(group_n[g]+1)/leaf_n[i]))))
        y=tree.posterior_predictive(leaf,rng); tree.observe(leaf,y)
        group_n[g]+=1; group_sum[g]+=y; leaf_n[leaf]+=1; selected.append((g,leaf,float(y)))
    return {'selected':selected,'root_means':(group_sum/np.maximum(group_n,1)).tolist(),
            'group_visits':group_n.tolist(),'leaf_visits':leaf_n.tolist()}


def run_uct(tree: GaussianBanditTree, budget: int, *, exploration=1.4, seed=0):
    """Deprecated compatibility alias; this is hierarchical UCB, not UCT."""
    import warnings
    warnings.warn(
        "run_uct is a legacy name for a noncanonical hierarchical UCB heuristic; "
        "use run_hierarchical_ucb and do not report it as canonical UCT/MCTS",
        DeprecationWarning,
        stacklevel=2,
    )
    return run_hierarchical_ucb(tree, budget, exploration=exploration, seed=seed)
