"""Independent tabular Bayesian-RL reference baselines (v7.74-v7.77).

Implementations are derived from published algorithm descriptions, not copied
from author repositories. They are deliberately scoped to finite tabular MDPs
with known bounded transition rewards and independent Dirichlet transition
rows. This module is a transparent research implementation, not a claim of
bitwise parity with Guez C++ or the BBRL C++ library.

Algorithms:
- BEB-KN: Kolter & Ng (2009), bonus beta/(1 + alpha_0(s,a)) on the posterior
  mean MDP, where alpha_0 includes prior pseudo-count mass and observations.
- SBOSS: Algorithm 9-10 in Castronovo et al. (2016), mean-MDP drift trigger,
  K=max_y sigma^2/epsilon posterior transition-row samples, merged action MDP,
  value iteration, and action-space projection. Integer K is rounded upward
  and at least one sample is retained; this rounding guard is an explicit
  implementation convention.
- BFS3-FSSS: Algorithms 6-8 in Castronovo et al. (2016), finite-depth FSSS
  with posterior-sampled transition model, C successor samples, upper/lower
  bounds and optimistic successor expansion. It is a Python reference port of
  the published pseudocode, not BBRL binary parity.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
import random
from typing import Sequence

Tensor3 = Sequence[Sequence[Sequence[float]]]


def _finite(x, name):
    x=float(x)
    if not math.isfinite(x): raise ValueError(f"{name} must be finite")
    return x


class DirichletTabularPosterior:
    """Independent Dirichlet rows with a known transition reward tensor."""
    def __init__(self, prior: Tensor3, rewards: Tensor3, counts: Tensor3 | None=None):
        self.prior=tuple(tuple(tuple(_finite(v,"prior") for v in row) for row in s) for s in prior)
        self.rewards=tuple(tuple(tuple(_finite(v,"reward") for v in row) for row in s) for s in rewards)
        self.n_states=len(self.prior)
        if self.n_states < 1: raise ValueError("at least one state is required")
        if len(self.rewards)!=self.n_states: raise ValueError("reward state dimension mismatch")
        self.n_actions=len(self.prior[0])
        if self.n_actions < 1: raise ValueError("at least one action is required")
        for s in range(self.n_states):
            if len(self.prior[s])!=self.n_actions or len(self.rewards[s])!=self.n_actions: raise ValueError("action dimension mismatch")
            for a in range(self.n_actions):
                if len(self.prior[s][a])!=self.n_states or len(self.rewards[s][a])!=self.n_states: raise ValueError("successor dimension mismatch")
                if any(v<=0 for v in self.prior[s][a]): raise ValueError("Dirichlet prior parameters must be positive")
        if counts is None:
            self.counts=[[[0.0]*self.n_states for _ in range(self.n_actions)] for _ in range(self.n_states)]
        else:
            if any(isinstance(v,bool) for st in counts for row in st for v in row): raise ValueError("boolean transition counts are invalid")
            self.counts=[[[float(v) for v in row] for row in state] for state in counts]
            if len(self.counts)!=self.n_states or any(len(st)!=self.n_actions for st in self.counts) or any(len(row)!=self.n_states for st in self.counts for row in st): raise ValueError("count dimensions mismatch")
            if any(not math.isfinite(v) or v<0 for st in self.counts for row in st for v in row): raise ValueError("counts must be finite and nonnegative")

    def parameters(self,s,a):
        return tuple(self.prior[s][a][j]+self.counts[s][a][j] for j in range(self.n_states))

    def mean_row(self,s,a):
        p=self.parameters(s,a); z=math.fsum(p)
        return tuple(x/z for x in p)

    def variance_row(self,s,a):
        p=self.parameters(s,a); z=math.fsum(p)
        return tuple(x*(z-x)/(z*z*(z+1.0)) for x in p)

    def sample_row(self,s,a,rng):
        p=self.parameters(s,a); draws=[rng.gammavariate(x,1.0) for x in p]; z=math.fsum(draws)
        if z<=0 or not math.isfinite(z): raise ArithmeticError("invalid Dirichlet draw")
        return tuple(x/z for x in draws)

    def update(self,s,a,next_state):
        if any(isinstance(x,bool) or not isinstance(x,int) for x in (s,a,next_state)): raise ValueError("indices must be integers")
        if not 0<=s<self.n_states or not 0<=a<self.n_actions or not 0<=next_state<self.n_states: raise ValueError("transition index out of range")
        self.counts[s][a][next_state]+=1.0

    def expected_reward(self,s,a,row=None):
        p=self.mean_row(s,a) if row is None else row
        return math.fsum(p[j]*self.rewards[s][a][j] for j in range(self.n_states))

    def sample_model(self,seed):
        rng=random.Random(seed)
        return tuple(tuple(self.sample_row(s,a,rng) for a in range(self.n_actions)) for s in range(self.n_states))


def _value_iteration(action_models, gamma, *, tolerance=1e-10, max_iterations=10000):
    """Value iteration for state-specific action lists (base action, row, reward)."""
    n=len(action_models); values=[0.0]*n; policy=[0]*n
    for iteration in range(max_iterations):
        delta=0.0; updated=[0.0]*n
        for s, actions in enumerate(action_models):
            if not actions: raise ValueError(f"state {s} has no available action")
            candidates=[]
            for base_action, probs, expected_reward in actions:
                q=expected_reward+gamma*math.fsum(probs[j]*values[j] for j in range(n))
                candidates.append((q,base_action))
            best=max(candidates,key=lambda x:x[0]); updated[s]=best[0]; policy[s]=best[1]
            delta=max(delta,abs(updated[s]-values[s]))
        values=updated
        if delta<tolerance: return tuple(values),tuple(policy),iteration+1
    return tuple(values),tuple(policy),max_iterations


@dataclass(frozen=True)
class BEBConfig:
    beta: float
    gamma: float=0.95
    tolerance: float=1e-10
    max_iterations: int=10000
    def __post_init__(self):
        if not math.isfinite(self.beta) or self.beta<0: raise ValueError("beta must be finite and nonnegative")
        if not 0<=self.gamma<1: raise ValueError("gamma must be in [0,1)")
        if not math.isfinite(self.tolerance) or self.tolerance<=0: raise ValueError("tolerance must be finite and positive")
        if isinstance(self.max_iterations,bool) or not isinstance(self.max_iterations,int) or self.max_iterations<1: raise ValueError("max_iterations must be a positive integer")


class BEBReferenceAgent:
    """Kolter-Ng BEB: posterior mean MDP + beta/(1+alpha_0(s,a))."""
    algorithm_id="BEB_KOLTER_NG_2009"
    def __init__(self, posterior: DirichletTabularPosterior, config: BEBConfig):
        self.posterior=posterior; self.config=config; self.last_diagnostics={}

    def bonus(self,state:int,action:int) -> float:
        if not 0<=state<self.posterior.n_states or not 0<=action<self.posterior.n_actions:
            raise ValueError("invalid state/action")
        alpha0=math.fsum(self.posterior.parameters(state,action))
        return self.config.beta/(1.0+alpha0)

    def plan(self,state:int):
        if not 0<=state<self.posterior.n_states: raise ValueError("invalid state")
        p=self.posterior; models=[]
        for s in range(p.n_states):
            row_actions=[]
            for a in range(p.n_actions):
                row=p.mean_row(s,a)
                bonus=self.bonus(s,a)
                row_actions.append((a,row,p.expected_reward(s,a,row)+bonus))
            models.append(row_actions)
        values,policy,nit=_value_iteration(models,self.config.gamma,tolerance=self.config.tolerance,max_iterations=self.config.max_iterations)
        self.last_diagnostics={"algorithm_id":self.algorithm_id,"bonus":"beta/(1+sum posterior Dirichlet parameters)","beta":self.config.beta,"iterations":nit,"value_at_state":values[state]}
        return policy[state]

    def observe(self,s,a,next_state,reward=None):
        if any(isinstance(x,bool) or not isinstance(x,int) for x in (s,a,next_state)) or not 0<=s<self.posterior.n_states or not 0<=a<self.posterior.n_actions or not 0<=next_state<self.posterior.n_states: raise ValueError("transition index out of range")
        expected=self.posterior.rewards[s][a][next_state]
        if reward is not None and not math.isclose(float(reward),expected,rel_tol=0,abs_tol=1e-12): raise ValueError("observed reward conflicts with known reward tensor")
        self.posterior.update(s,a,next_state)


@dataclass(frozen=True)
class SBOSSConfig:
    epsilon: float
    delta: float
    gamma: float=0.95
    max_samples_per_row: int=10000
    tolerance: float=1e-10
    def __post_init__(self):
        if not math.isfinite(self.epsilon) or self.epsilon<=0: raise ValueError("epsilon must be positive")
        if not math.isfinite(self.delta) or self.delta<0: raise ValueError("delta must be nonnegative")
        if not 0<=self.gamma<1: raise ValueError("gamma must be in [0,1)")
        if isinstance(self.max_samples_per_row,bool) or not isinstance(self.max_samples_per_row,int) or self.max_samples_per_row<1: raise ValueError("sample cap must be a positive integer")
        if not math.isfinite(self.tolerance) or self.tolerance<=0: raise ValueError("tolerance must be finite and positive")


class SBOSSReferenceAgent:
    """SBOSS pseudocode port with explicit integer/sample-cap conventions."""
    algorithm_id="SBOSS_CASTRO_PRECUP_2010_PSEUDOCODE_PORT"
    def __init__(self,posterior:DirichletTabularPosterior,config:SBOSSConfig):
        self.posterior=posterior; self.config=config; self._last_mean=None; self._policy=None; self._last_diag={}

    def _drift(self,mean):
        if self._last_mean is None: return math.inf
        worst=0.0; p=self.posterior
        for s in range(p.n_states):
            for a in range(p.n_actions):
                var=p.variance_row(s,a)
                terms=[]
                for j in range(p.n_states):
                    diff=abs(mean[s][a][j]-self._last_mean[s][a][j]); sd=math.sqrt(var[j])
                    terms.append(0.0 if diff==0 and sd==0 else (math.inf if sd==0 else diff/sd))
                worst=max(worst,math.fsum(terms))
        return worst

    def _rebuild(self,mean,seed):
        p=self.posterior; rng=random.Random(seed); models=[[] for _ in range(p.n_states)]; sample_counts=[]; capped=False
        for s in range(p.n_states):
            per_action=[]
            for a in range(p.n_actions):
                variance=p.variance_row(s,a)
                requested=max(1,math.ceil(max(variance)/self.config.epsilon))
                k=min(requested,self.config.max_samples_per_row); capped |= k<requested
                per_action.append(k)
                for _ in range(k):
                    row=p.sample_row(s,a,rng)
                    models[s].append((a,row,p.expected_reward(s,a,row)))
            sample_counts.append(per_action)
        values,policy,nit=_value_iteration(models,self.config.gamma,tolerance=self.config.tolerance)
        self._last_mean=mean; self._policy=policy
        self._last_diag={"algorithm_id":self.algorithm_id,"samples_per_state_action":sample_counts,"sample_cap_hit":capped,"value_iteration_iterations":nit,"sample_order":"per-state, per-base-action; action projection stores original action label"}

    def plan(self,state:int,*,seed:int):
        if not 0<=state<self.posterior.n_states: raise ValueError("invalid state")
        if isinstance(seed,bool) or not isinstance(seed,int) or seed<0: raise ValueError("seed must be nonnegative integer")
        p=self.posterior; mean=tuple(tuple(p.mean_row(s,a) for a in range(p.n_actions)) for s in range(p.n_states))
        drift=self._drift(mean); rebuild=self._policy is None or drift>self.config.delta
        if rebuild: self._rebuild(mean,seed)
        self._last_diag={**self._last_diag,"drift_at_decision":drift,"policy_rebuilt":rebuild,"delta":self.config.delta,"epsilon":self.config.epsilon}
        return self._policy[state]

    @property
    def diagnostics(self): return dict(self._last_diag)

    def observe(self,s,a,next_state): self.posterior.update(s,a,next_state)


@dataclass(frozen=True)
class BFS3Config:
    K: int
    C: int
    depth: int
    gamma: float=0.95
    max_fsss_nodes: int=100000
    def __post_init__(self):
        for name,value in (("K",self.K),("C",self.C),("depth",self.depth),("max_fsss_nodes",self.max_fsss_nodes)):
            if isinstance(value,bool) or not isinstance(value,int) or value<1: raise ValueError(f"{name} must be a positive integer")
        if not 0<=self.gamma<1: raise ValueError("gamma must be in [0,1)")


class BFS3FSSSReferenceAgent:
    """Bounded BFS3/FSSS reference implementation based on Algorithms 6-8.

    One posterior-sampled model is held fixed for each planning call. At the
    root, C successor/reward samples are drawn from the posterior-mean MDP.
    Each successor is evaluated by K FSSS rollouts over the sampled model.
    Every newly visited (state, depth) node receives C samples per action;
    optimistic action and successor selection uses upper/lower value bounds.
    A hard node cap is an explicit engineering safety control.
    """
    algorithm_id="BFS3_FSSS_PSEUDOCODE_PORT"
    def __init__(self,posterior:DirichletTabularPosterior,config:BFS3Config):
        self.posterior=posterior; self.config=config; self.last_diagnostics={}

    def plan(self,state:int,*,seed:int):
        p=self.posterior; cfg=self.config
        if not 0<=state<p.n_states: raise ValueError("invalid state")
        if isinstance(seed,bool) or not isinstance(seed,int) or seed<0: raise ValueError("seed must be nonnegative integer")
        rng=random.Random(seed)
        sampled=p.sample_model(seed + 7919)
        mean=tuple(tuple(p.mean_row(s,a) for a in range(p.n_actions)) for s in range(p.n_states))
        rmin=min(v for st in p.rewards for row in st for v in row)
        rmax=max(v for st in p.rewards for row in st for v in row)
        nodes={}; node_counter=0; cap_hit=False

        def value_bounds(h):
            if h<=0: return (0.0,0.0)
            factor=(1.0-cfg.gamma**h)/(1.0-cfg.gamma)
            return (rmin*factor,rmax*factor)

        def get_node(s,depth,remaining):
            nonlocal node_counter,cap_hit
            key=(s,depth)
            if key in nodes: return nodes[key]
            if node_counter>=cfg.max_fsss_nodes:
                cap_hit=True
                return None
            node_counter+=1
            lo,hi=value_bounds(remaining)
            action_samples=[]; child_bounds={}
            for a in range(p.n_actions):
                samples=[]; row=sampled[s][a]
                for _ in range(cfg.C):
                    u=rng.random(); cumulative=0.0; nxt=p.n_states-1
                    for j,prob in enumerate(row):
                        cumulative+=prob
                        if u<cumulative: nxt=j; break
                    samples.append((nxt,p.rewards[s][a][nxt]))
                    child_bounds.setdefault(nxt,list(value_bounds(remaining-1)))
                action_samples.append(samples)
            node={"samples":action_samples,"child_bounds":child_bounds,"q_lower":[lo]*p.n_actions,"q_upper":[hi]*p.n_actions,"lower":lo,"upper":hi,"remaining":remaining}
            nodes[key]=node
            backup(node)
            return node

        def backup(node):
            for a,samples in enumerate(node["samples"]):
                qlo=math.fsum(r+cfg.gamma*node["child_bounds"][nxt][0] for nxt,r in samples)/cfg.C
                qhi=math.fsum(r+cfg.gamma*node["child_bounds"][nxt][1] for nxt,r in samples)/cfg.C
                node["q_lower"][a]=qlo; node["q_upper"][a]=qhi
            node["lower"]=max(node["q_lower"]); node["upper"]=max(node["q_upper"])

        def rollout(s,depth,remaining):
            if remaining<=0: return
            node=get_node(s,depth,remaining)
            if node is None: return
            backup(node)
            chosen=max(range(p.n_actions),key=lambda a:node["q_upper"][a])
            frequencies={}
            for nxt,_ in node["samples"][chosen]: frequencies[nxt]=frequencies.get(nxt,0)+1
            target=max(frequencies,key=lambda nxt:(node["child_bounds"][nxt][1]-node["child_bounds"][nxt][0])*frequencies[nxt])
            if remaining > 1:
                child=get_node(target,depth+1,remaining-1)
                if child is not None:
                    rollout(target,depth+1,remaining-1)
                    node["child_bounds"][target]=[child["lower"],child["upper"]]
                    backup(node)
            else:
                node["child_bounds"][target]=[0.0,0.0]
                backup(node)

        root_q=[]
        for a in range(p.n_actions):
            total=0.0
            for _ in range(cfg.C):
                row=mean[state][a]; u=rng.random(); cumulative=0.0; nxt=p.n_states-1
                for j,prob in enumerate(row):
                    cumulative+=prob
                    if u<cumulative: nxt=j; break
                reward=p.rewards[state][a][nxt]
                fsss_node=get_node(nxt,1,cfg.depth-1)
                if fsss_node is not None:
                    for _rollout in range(cfg.K): rollout(nxt,1,cfg.depth-1)
                    continuation=fsss_node["upper"]
                else:
                    continuation=value_bounds(cfg.depth-1)[1]
                total += reward + cfg.gamma*continuation
            root_q.append(total/cfg.C)
        action=max(range(p.n_actions),key=lambda a:root_q[a])
        self.last_diagnostics={"algorithm_id":self.algorithm_id,"root_q":root_q,"K":cfg.K,"C":cfg.C,"depth":cfg.depth,"fsss_nodes":node_counter,"node_cap_hit":cap_hit,"posterior_model_sampled_once_per_plan":True,"fsss_bound_type":"empirical_successor_frequency_upper_lower_bounds"}
        return action

    def observe(self,s,a,next_state): self.posterior.update(s,a,next_state)
