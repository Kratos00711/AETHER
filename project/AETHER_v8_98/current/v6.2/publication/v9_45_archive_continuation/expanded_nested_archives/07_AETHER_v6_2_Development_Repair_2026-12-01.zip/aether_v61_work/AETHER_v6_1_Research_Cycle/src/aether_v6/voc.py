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
            loc = np.broadcast_to(self.mu[group], (samples, inner_samples, len(group))).copy()
            scale = np.broadcast_to(
                np.sqrt(self.var[group]), (samples, inner_samples, len(group))
            ).copy()
            loc[:, :, local_index] = post_mu[:, None]
            scale[:, :, local_index] = np.sqrt(post_var)
            draws = inner_rng.normal(loc=loc, scale=scale)
            changed_group_value = np.max(draws, axis=2).mean(axis=1)

        after_best = np.maximum(changed_group_value, other_value)
        estimate = float(np.mean(after_best - base))
        # Finite Monte Carlo noise can produce a tiny negative estimate even
        # though the population value of computation is nonnegative.
        return max(0.0, estimate)

    def choose_computation(self,kind='static',*,samples=12000,seed=0):
        scores=[self.voc(i,kind,samples=samples,seed=seed+i*7919) for i in range(len(self.mu))]
        i=int(np.argmax(scores)); return i,np.asarray(scores)
    def run(self,budget,kind='static',*,samples=12000,seed=0):
        rng=np.random.default_rng(seed); selected=[]
        for t in range(budget):
            leaf,scores=self.choose_computation(kind,samples=samples,seed=seed+t*104729)
            y=self.posterior_predictive(leaf,rng); self.observe(leaf,y); selected.append((leaf,float(y),float(scores[leaf])))
        return {'selected':selected,'root_values':self.static_root_values().tolist(),
                'posterior_means':self.mu.tolist(),'posterior_variances':self.var.tolist()}

def run_uct(tree:GaussianBanditTree,budget:int,*,exploration=1.4,seed=0):
    """Standard UCT tree policy on root groups and leaf computations."""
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
            # Leaf UCT scores use posterior sample means as empirical Q estimates.
            leaf=int(max(leaves,key=lambda i:(tree.mu[i]+exploration*np.sqrt(np.log(group_n[g]+1)/leaf_n[i]))))
        y=tree.posterior_predictive(leaf,rng); tree.observe(leaf,y)
        group_n[g]+=1; group_sum[g]+=y; leaf_n[leaf]+=1; selected.append((g,leaf,float(y)))
    return {'selected':selected,'root_means':(group_sum/np.maximum(group_n,1)).tolist(),
            'group_visits':group_n.tolist(),'leaf_visits':leaf_n.tolist()}
