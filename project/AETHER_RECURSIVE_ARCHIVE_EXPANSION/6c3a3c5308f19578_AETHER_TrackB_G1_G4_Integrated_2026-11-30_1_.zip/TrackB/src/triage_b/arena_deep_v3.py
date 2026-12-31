
"""Arena-Deep v3: dependency-graph projects with Bayesian outcomes.

Public planning state contains only observed Beta counts and completed/probed
bitmasks. The simulator alone owns theta_star. Projects form a validated DAG;
building a project requires all prerequisites and yields a delayed/contingent
reward. Probing reveals a context outcome without building a project.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
from typing import NamedTuple, Sequence
import math
import random

@dataclass(frozen=True)
class Project:
    project_id: str
    context: int
    prerequisites: tuple[int, ...]
    base_reward: float
    success_bonus: float
    cost: float = 0.0
    synergy_bonus: float = 0.0

@dataclass(frozen=True)
class GraphSpec:
    agent_id: str
    horizon: int
    priors: tuple[tuple[float, float], ...]
    projects: tuple[Project, ...]
    probe_cost: float = 0.0
    stake: float = 1.0

    def __post_init__(self):
        if not self.agent_id or self.horizon < 1:
            raise ValueError("agent_id and positive horizon required")
        if not self.priors or any(len(p) != 2 or min(p) <= 0 or not all(math.isfinite(x) for x in p) for p in self.priors):
            raise ValueError("priors must be positive finite Beta pairs")
        if not math.isfinite(self.probe_cost) or self.probe_cost < 0 or not math.isfinite(self.stake) or self.stake <= 0:
            raise ValueError("invalid probe cost or stake")
        n=len(self.projects)
        if not n:
            raise ValueError("at least one project required")
        ids=[p.project_id for p in self.projects]
        if len(set(ids)) != n:
            raise ValueError("project IDs must be unique")
        for i,p in enumerate(self.projects):
            if p.context not in range(len(self.priors)):
                raise ValueError("project context out of range")
            if any(j not in range(n) or j == i for j in p.prerequisites):
                raise ValueError("invalid prerequisite")
            if len(set(p.prerequisites)) != len(p.prerequisites):
                raise ValueError("duplicate prerequisite")
            vals=(p.base_reward,p.success_bonus,p.cost,p.synergy_bonus)
            if not all(math.isfinite(x) for x in vals) or p.cost < 0:
                raise ValueError("invalid project payoff")
        # DAG check by DFS.
        visiting=set(); visited=set()
        def visit(i):
            if i in visiting: raise ValueError("project dependency graph contains a cycle")
            if i in visited: return
            visiting.add(i)
            for j in self.projects[i].prerequisites: visit(j)
            visiting.remove(i); visited.add(i)
        for i in range(n): visit(i)

class Action(NamedTuple):
    kind: str
    index: int

# State: success/failure counts per context, completed project mask, probed-context mask.
State = tuple[tuple[int, ...], int, int]

def initial_state(spec: GraphSpec) -> State:
    return (tuple(0 for _ in range(2*len(spec.priors))), 0, 0)

def beta_mean(spec: GraphSpec, counts: tuple[int,...], c: int) -> float:
    a,b=spec.priors[c]
    return (a+counts[2*c])/(a+b+counts[2*c]+counts[2*c+1])

def legal_actions(spec: GraphSpec, state: State) -> tuple[Action,...]:
    counts,done,probed=state
    out=[]
    for c in range(len(spec.priors)):
        if not (probed & (1<<c)):
            out.append(Action("probe",c))
    for i,p in enumerate(spec.projects):
        if done & (1<<i): continue
        if all(done & (1<<j) for j in p.prerequisites):
            out.append(Action("build",i))
    return tuple(out)

def transition(spec: GraphSpec, state: State, action: Action, outcome: int) -> tuple[State,float]:
    counts,done,probed=state
    if outcome not in (0,1): raise ValueError("outcome must be binary")
    cc=list(counts)
    if action.kind=="probe":
        c=action.index
        if c not in range(len(spec.priors)) or probed & (1<<c): raise ValueError("illegal probe")
        cc[2*c+(0 if outcome==1 else 1)]+=1
        return (tuple(cc),done,probed | (1<<c)), -spec.probe_cost
    if action.kind=="build":
        i=action.index
        if i not in range(len(spec.projects)):
            raise ValueError("project index out of range")
        if done & (1<<i) or not all(done & (1<<j) for j in spec.projects[i].prerequisites):
            raise ValueError("illegal build")
        p=spec.projects[i]
        cc[2*p.context+(0 if outcome==1 else 1)]+=1
        # Synergy is earned only when all prerequisite projects were already completed.
        reward=spec.stake*(p.base_reward + p.success_bonus*outcome + p.synergy_bonus) - p.cost
        return (tuple(cc),done | (1<<i),probed), reward
    raise ValueError("unknown action")

def outcome_probability(spec: GraphSpec, counts: tuple[int,...], context: int) -> float:
    return beta_mean(spec,counts,context)

def exact_bayes_adaptive_dp(spec: GraphSpec):
    """Return exact value and a deterministic optimal action table."""
    @lru_cache(None)
    def value(state: State, t: int) -> float:
        if t == 0: return 0.0
        actions=legal_actions(spec,state)
        if not actions: return 0.0
        best=0.0  # stopping is always allowed
        for a in actions:
            c = a.index if a.kind=="probe" else spec.projects[a.index].context
            p=outcome_probability(spec,state[0],c)
            s0,r0=transition(spec,state,a,0)
            s1,r1=transition(spec,state,a,1)
            q=(1-p)*(r0+value(s0,t-1))+p*(r1+value(s1,t-1))
            if q>best: best=q
        return best
    @lru_cache(None)
    def policy(state: State,t:int):
        if t==0:return None
        best=0.0; best_a=None
        for a in legal_actions(spec,state):
            c=a.index if a.kind=="probe" else spec.projects[a.index].context
            p=outcome_probability(spec,state[0],c)
            s0,r0=transition(spec,state,a,0); s1,r1=transition(spec,state,a,1)
            q=(1-p)*(r0+value(s0,t-1))+p*(r1+value(s1,t-1))
            if q>best+1e-12: best=q; best_a=a
        return best_a
    return value(initial_state(spec),spec.horizon), value, policy

def exhaustive_policy_value(spec: GraphSpec, policy_fn=None) -> float:
    """Unmemoized exhaustive policy-tree expectation; independent DP check."""
    if policy_fn is None:
        _,_,policy_fn=exact_bayes_adaptive_dp(spec)
    def rec(state,t):
        if t==0:return 0.0
        a=policy_fn(state,t)
        if a is None:return 0.0
        c=a.index if a.kind=="probe" else spec.projects[a.index].context
        p=outcome_probability(spec,state[0],c)
        s0,r0=transition(spec,state,a,0); s1,r1=transition(spec,state,a,1)
        return (1-p)*(r0+rec(s0,t-1))+p*(r1+rec(s1,t-1))
    return rec(initial_state(spec),spec.horizon)

def simulate_episode(spec: GraphSpec, theta_star: Sequence[float], policy_fn, seed: int) -> float:
    """Execute a public-state policy; theta_star is held only by this simulator."""
    if len(theta_star)!=len(spec.priors) or any(not 0<=x<=1 for x in theta_star):
        raise ValueError("theta_star must contain one probability per context")
    rng=random.Random(seed); state=initial_state(spec); total=0.0
    for t in range(spec.horizon,0,-1):
        action=policy_fn(state,t)
        if action is None: break
        c=action.index if action.kind=="probe" else spec.projects[action.index].context
        y=int(rng.random()<theta_star[c])
        state,r=transition(spec,state,action,y); total+=r
    return total

def exact_policy_value_under_prior(spec: GraphSpec, policy_fn) -> float:
    """Exact prior-expected value of a fixed public-state policy by tree enumeration."""
    return exhaustive_policy_value(spec,policy_fn)


def b1_greedy_policy(spec: GraphSpec):
    """Exact one-step posterior-mean greedy policy (myopic immediate reward)."""
    def choose(state: State, t: int):
        best=0.0; best_action=None
        for a in legal_actions(spec,state):
            c=a.index if a.kind=="probe" else spec.projects[a.index].context
            p=outcome_probability(spec,state[0],c)
            _,r0=transition(spec,state,a,0); _,r1=transition(spec,state,a,1)
            immediate=(1-p)*r0+p*r1
            if immediate>best+1e-12:
                best=immediate; best_action=a
        return best_action
    return choose

def depth_limited_expectimax_policy(spec: GraphSpec, depth: int):
    """Depth-d exact posterior-predictive search with B1 policy-rollout tail."""
    if depth < 1: raise ValueError("depth must be positive")
    b1=b1_greedy_policy(spec)
    @lru_cache(None)
    def tail(state: State,t:int)->float:
        if t<=0:return 0.0
        a=b1(state,t)
        if a is None:return 0.0
        c=a.index if a.kind=="probe" else spec.projects[a.index].context
        p=outcome_probability(spec,state[0],c)
        s0,r0=transition(spec,state,a,0); s1,r1=transition(spec,state,a,1)
        return (1-p)*(r0+tail(s0,t-1))+p*(r1+tail(s1,t-1))
    @lru_cache(None)
    def search_value(state:State,t:int,d:int)->float:
        if t<=0:return 0.0
        if d<=0:return tail(state,t)
        best=tail(state,t)
        for a in legal_actions(spec,state):
            c=a.index if a.kind=="probe" else spec.projects[a.index].context
            p=outcome_probability(spec,state[0],c)
            s0,r0=transition(spec,state,a,0); s1,r1=transition(spec,state,a,1)
            q=(1-p)*(r0+search_value(s0,t-1,d-1))+p*(r1+search_value(s1,t-1,d-1))
            if q>best+1e-12:best=q
        return best
    @lru_cache(None)
    def choose_cached(state:State,t:int):
        if t<=0:return None
        best=tail(state,t); best_action=b1(state,t)
        for a in legal_actions(spec,state):
            c=a.index if a.kind=="probe" else spec.projects[a.index].context
            p=outcome_probability(spec,state[0],c)
            s0,r0=transition(spec,state,a,0); s1,r1=transition(spec,state,a,1)
            q=(1-p)*(r0+search_value(s0,t-1,depth-1))+p*(r1+search_value(s1,t-1,depth-1))
            if q>best+1e-12:best=q;best_action=a
        return best_action
    return choose_cached

def evaluate_policy_mc(spec: GraphSpec, policy_fn, n_worlds: int, episodes_per_world: int, seed: int):
    """Independent full-episode Monte Carlo evaluation with latent-world clusters."""
    if n_worlds<2 or episodes_per_world<1: raise ValueError("need >=2 worlds and >=1 episode/world")
    master=random.Random(seed)
    world_means=[]
    for w in range(n_worlds):
        theta=tuple(master.betavariate(a,b) for a,b in spec.priors)
        vals=[]
        for e in range(episodes_per_world):
            episode_seed=master.getrandbits(64)
            vals.append(simulate_episode(spec,theta,policy_fn,episode_seed))
        world_means.append(sum(vals)/len(vals))
    mean=sum(world_means)/len(world_means)
    variance=sum((x-mean)**2 for x in world_means)/(len(world_means)-1)
    se=math.sqrt(variance/len(world_means))
    return {"mean":mean,"se_world_clustered":se,"n_worlds":n_worlds,
            "episodes_per_world":episodes_per_world,"world_means":world_means}


def make_branching_graph_spec(agent_id: str = "branching",
                             layers: tuple[int, ...] = (2, 3, 4),
                             horizon: int = 8,
                             n_contexts: int = 3,
                             stake: float = 1.0) -> GraphSpec:
    """Deterministic layered DAG with branching prerequisites.

    Each project in layer l depends on one or two projects from layer l-1.
    This creates multiple routes and a nontrivial legal-action frontier.
    The function is for development stress tests, not a tuned benchmark.
    """
    if not layers or any(int(x) < 1 for x in layers) or n_contexts < 1:
        raise ValueError("layers and contexts must be positive")
    projects=[]
    previous=[]
    idx=0
    for layer,width in enumerate(layers):
        current=[]
        for j in range(width):
            if layer==0:
                prereq=()
            else:
                p1=previous[j % len(previous)]
                p2=previous[(j+1) % len(previous)] if len(previous)>1 and j%2==0 else p1
                prereq=tuple(dict.fromkeys((p1,p2)))
            context=(idx + layer + j) % n_contexts
            # Mildly heterogeneous values; later layers have larger contingent payoff.
            projects.append(Project(
                project_id=f"L{layer}P{j}", context=context,
                prerequisites=prereq,
                base_reward=0.08*(layer+1)-0.025,
                success_bonus=0.22+0.06*layer+0.015*j,
                cost=0.015*(j%3),
                synergy_bonus=0.035*layer,
            ))
            current.append(idx); idx+=1
        previous=current
    priors=tuple((2.0+0.3*c,2.0+0.2*(n_contexts-c)) for c in range(n_contexts))
    return GraphSpec(agent_id=agent_id,horizon=horizon,priors=priors,
                     projects=tuple(projects),probe_cost=0.025,stake=stake)


def expectimax_transition_budget(spec: GraphSpec, depth: int, state: State | None = None, horizon: int | None = None) -> int:
    """Count distinct simulated outcome transitions in depth-d expectimax.

    This is an algorithmic work proxy: every expanded action evaluates both
    binary outcomes once, with memoized belief-state subproblems. It excludes
    Python bookkeeping and is reported separately from wall-clock time.
    """
    if depth < 1: raise ValueError("depth must be positive")
    from functools import lru_cache
    b1=b1_greedy_policy(spec)
    seen=set()
    @lru_cache(None)
    def tail(state,t):
        if t<=0:return
        a=b1(state,t)
        if a is None:return
        c=a.index if a.kind=="probe" else spec.projects[a.index].context
        s0,_=transition(spec,state,a,0); s1,_=transition(spec,state,a,1)
        tail(s0,t-1); tail(s1,t-1)
    @lru_cache(None)
    def visit(state,t,d):
        if t<=0:return
        if d<=0:
            tail(state,t);return
        for a in legal_actions(spec,state):
            c=a.index if a.kind=="probe" else spec.projects[a.index].context
            s0,_=transition(spec,state,a,0); s1,_=transition(spec,state,a,1)
            seen.add((state,t,d,a))
            visit(s0,t-1,d-1); visit(s1,t-1,d-1)
    visit(initial_state(spec) if state is None else state, spec.horizon if horizon is None else horizon, depth)
    return 2*len(seen)
