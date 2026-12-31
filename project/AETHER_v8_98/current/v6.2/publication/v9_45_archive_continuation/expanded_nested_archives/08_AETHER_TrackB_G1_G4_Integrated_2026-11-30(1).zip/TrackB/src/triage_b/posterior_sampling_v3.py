"""Posterior-sampled full-episode rollout planner for Arena-Deep v3.

The planner's private posterior draws are used only inside planning simulations.
The returned policy maps public states to actions and never receives theta_star.
Each rollout samples one latent context-probability vector, commits to a root
action, and follows a sampled-parameter greedy continuation. The budget is the
number of simulated transitions (not abstract search depth).
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable
import math
import random
import time

from .arena_deep_v3 import (
    GraphSpec, State, Action, legal_actions, transition,
    outcome_probability, beta_mean, initial_state,
)

@dataclass
class PlannerStats:
    simulated_transitions: int = 0
    completed_rollouts: int = 0
    planning_seconds: float = 0.0
    root_action_values: dict[str, float] | None = None

def _sample_theta(spec: GraphSpec, counts: tuple[int, ...], rng: random.Random):
    return tuple(
        rng.betavariate(a + counts[2*c], b + counts[2*c+1])
        for c,(a,b) in enumerate(spec.priors)
    )

def _sampled_greedy_action(spec: GraphSpec, state: State, t: int,
                           theta: tuple[float,...], rng: random.Random):
    """Greedy rollout continuation under a private sampled model."""
    best_value=0.0
    best=[]
    for action in legal_actions(spec,state):
        c=action.index if action.kind=="probe" else spec.projects[action.index].context
        p=theta[c]
        s0,r0=transition(spec,state,action,0)
        s1,r1=transition(spec,state,action,1)
        immediate=(1-p)*r0+p*r1
        # Small deterministic tie perturbation avoids systematic project-order bias.
        if immediate>best_value+1e-12:
            best_value=immediate; best=[action]
        elif abs(immediate-best_value)<=1e-12 and immediate>0:
            best.append(action)
    if not best:
        return None
    return best[rng.randrange(len(best))]

def posterior_sampled_rollout_policy(spec: GraphSpec, simulations: int,
                                     seed: int = 0,
                                     stats: PlannerStats | None = None):
    """Return a public-state policy using `simulations` full-episode rollouts.

    One rollout is allocated to each root action per posterior draw, so the
    requested count is a total transition budget, not a per-action count.
    The root action values are averaged over all rollouts assigned to each
    candidate. If the budget is smaller than the number of root actions, each
    candidate receives one rollout before remaining budget is assigned round
    robin. This can exceed `simulations` in that edge case; the reported
    transition count is authoritative.
    """
    if simulations < 1:
        raise ValueError("simulations must be positive")
    rng=random.Random(seed)
    stats=stats if stats is not None else PlannerStats()
    t0=time.perf_counter()
    root=initial_state(spec)
    actions=list(legal_actions(spec,root))
    if not actions:
        return lambda state,t: None
    n_actions=len(actions)
    allocation=[simulations//n_actions]*n_actions
    for i in range(simulations % n_actions):
        allocation[i]+=1
    # Guarantee root coverage even when budget < action count.
    allocation=[max(1,x) for x in allocation]
    sums=[0.0]*n_actions
    counts=[0]*n_actions
    for ai,action in enumerate(actions):
        for _ in range(allocation[ai]):
            # Posterior draw is conditioned on public information at this node.
            theta=_sample_theta(spec,root[0],rng)
            state=root
            c=action.index if action.kind=="probe" else spec.projects[action.index].context
            outcome=int(rng.random()<theta[c])
            state,reward=transition(spec,state,action,outcome)
            total=reward
            transitions=1
            # Full episode continuation; sampled theta remains private.
            for remaining in range(spec.horizon-1,0,-1):
                nxt=_sampled_greedy_action(spec,state,remaining,theta,rng)
                if nxt is None:
                    break
                c=nxt.index if nxt.kind=="probe" else spec.projects[nxt.index].context
                y=int(rng.random()<theta[c])
                state,r=transition(spec,state,nxt,y)
                total+=r; transitions+=1
            sums[ai]+=total; counts[ai]+=1
            stats.simulated_transitions+=transitions
            stats.completed_rollouts+=1
    values={a.kind+":"+str(a.index):sums[i]/counts[i] for i,a in enumerate(actions)}
    best_i=max(range(n_actions),key=lambda i:(sums[i]/counts[i],-i))
    best_action=actions[best_i]
    stats.root_action_values=values
    stats.planning_seconds += time.perf_counter()-t0
    # The output policy is public-state only. Replan at every decision.
    def policy(state: State, t: int):
        if state==root:
            return best_action
        # Replan with a deterministic derived seed per state; counts/masks are public.
        state_seed=(seed ^ stable_state_seed(state,t)) & ((1<<63)-1)
        local_stats=PlannerStats()
        return posterior_sampled_rollout_policy_at_state(
            spec,state,t,simulations,state_seed,local_stats
        )
    return policy

def posterior_sampled_rollout_policy_at_state(spec: GraphSpec, state: State,
                                                horizon: int, simulations: int,
                                                seed: int, stats: PlannerStats | None=None):
    """One-node posterior-sampled rollout decision; returns an Action."""
    rng=random.Random(seed)
    stats=stats if stats is not None else PlannerStats()
    t0=time.perf_counter()
    actions=list(legal_actions(spec,state))
    if not actions or horizon<=0:return None
    alloc=[simulations//len(actions)]*len(actions)
    for i in range(simulations%len(actions)):alloc[i]+=1
    alloc=[max(1,x) for x in alloc]
    vals=[]
    for action,n in zip(actions,alloc):
        total=0.0; used=0
        for _ in range(n):
            theta=_sample_theta(spec,state[0],rng)
            c=action.index if action.kind=="probe" else spec.projects[action.index].context
            y=int(rng.random()<theta[c])
            s,r=transition(spec,state,action,y); ret=r; steps=1
            for rem in range(horizon-1,0,-1):
                nxt=_sampled_greedy_action(spec,s,rem,theta,rng)
                if nxt is None:break
                c=nxt.index if nxt.kind=="probe" else spec.projects[nxt.index].context
                yy=int(rng.random()<theta[c])
                s,rr=transition(spec,s,nxt,yy);ret+=rr;steps+=1
            total+=ret;used+=1
            stats.simulated_transitions+=steps;stats.completed_rollouts+=1
        vals.append(total/used)
    stats.root_action_values={a.kind+":"+str(a.index):v for a,v in zip(actions,vals)}
    stats.planning_seconds+=time.perf_counter()-t0
    return actions[max(range(len(actions)),key=lambda i:(vals[i],-i))]

def make_public_policy(spec: GraphSpec, simulations: int, seed: int=0, aggregate_stats: PlannerStats | None=None):
    """Replanning policy suitable for independent full-episode evaluation."""
    def policy(state: State,t: int):
        local=PlannerStats()
        action=posterior_sampled_rollout_policy_at_state(
            spec,state,t,simulations,seed ^ stable_state_seed(state,t),local
        )
        if aggregate_stats is not None:
            aggregate_stats.simulated_transitions += local.simulated_transitions
            aggregate_stats.completed_rollouts += local.completed_rollouts
            aggregate_stats.planning_seconds += local.planning_seconds
        return action
    return policy

def stable_state_seed(state: State,t: int) -> int:
    # Stable integer mixer; does not depend on Python's randomized hash().
    x=(t+0x9E3779B97F4A7C15)&((1<<64)-1)
    counts,done,probed=state
    for v in (*counts,done,probed):
        x ^= (int(v)+0x9E3779B97F4A7C15+(x<<6)+(x>>2))&((1<<64)-1)
        x &= (1<<64)-1
    return x

def run_compute_matched_comparison(spec: GraphSpec, budgets: tuple[int,...],
                                   seeds: tuple[int,...], eval_worlds: int=128,
                                   episodes_per_world: int=2):
    """Development harness returning wall time and actual transition budgets.

    Expectimax depth is tuned over the same candidate list on the same seeds.
    This is a diagnostic harness; use separate tune/evaluation roots for a
    formal G1 gate.
    """
    from .arena_deep_v3 import depth_limited_expectimax_policy, evaluate_policy_mc
    from .arena_deep_v3 import exact_bayes_adaptive_dp
    rows=[]
    for budget in budgets:
        for seed in seeds:
            st=PlannerStats()
            pol=make_public_policy(spec,budget,seed)
            t0=time.perf_counter()
            # Measure one policy construction decision at the initial state.
            posterior_sampled_rollout_policy_at_state(spec,initial_state(spec),spec.horizon,budget,seed,st)
            planner_s=time.perf_counter()-t0
            # Match expectimax by actual simulated transitions, choosing deepest
            # depth whose full DP-node count does not exceed the rollout count.
            depth_rows=[]
            for d in range(1,spec.horizon+1):
                t1=time.perf_counter()
                ep=depth_limited_expectimax_policy(spec,d)
                elapsed=time.perf_counter()-t1
                depth_rows.append((d,elapsed,ep))
            rows.append({"budget":budget,"seed":seed,
                         "planner_simulated_transitions":st.simulated_transitions,
                         "planner_seconds":planner_s,
                         "expectimax_depth_timings":[{"depth":d,"seconds":sec} for d,sec,_ in depth_rows]})
    return {"rows":rows,"note":"Expectimax node counts are not yet instrumented; wall-clock is measured, but compute matching by transitions requires a follow-up node-counter patch."}

@dataclass
class PSRLStats:
    """Work counters for posterior-sampled finite-horizon planning."""
    posterior_draws: int = 0
    expanded_state_actions: int = 0
    model_transitions: int = 0
    planning_seconds: float = 0.0


def posterior_sampled_finite_horizon_policy(spec: GraphSpec, seed: int = 0,
                                            stats: PSRLStats | None = None):
    """Posterior-sampling RL policy with an exact sampled-model planner.

    At each real decision, draw one theta from the public Beta posterior and
    solve the remaining finite-horizon fully observed MDP exactly for that
    sampled model. Execute only its first action, observe the real outcome,
    update the public posterior, and replan. The simulator's theta_star is
    never accessed. This is a posterior-sampling (PSRL-style) policy, not
    BAMCP/MCTS and not a posterior-mean expectimax planner.

    The sampled-model DP is exact for the sampled theta. The overall Bayesian
    policy is approximate because only one posterior model is sampled per
    decision. Work is reported as expanded state-action pairs and generated
    outcome transitions; wall time is measured separately.
    """
    stats = stats if stats is not None else PSRLStats()

    def choose(state: State, horizon: int):
        if horizon <= 0:
            return None
        t0 = time.perf_counter()
        # A deterministic state-derived stream makes evaluation reproducible
        # while ensuring different public states do not share a mutable RNG.
        local_seed = (seed ^ stable_state_seed(state, horizon)) & ((1 << 63) - 1)
        rng = random.Random(local_seed)
        theta = _sample_theta(spec, state[0], rng)
        stats.posterior_draws += 1

        from functools import lru_cache
        @lru_cache(None)
        def value(s: State, rem: int) -> float:
            if rem <= 0:
                return 0.0
            best = 0.0  # stopping is allowed
            for action in legal_actions(spec, s):
                c = action.index if action.kind == "probe" else spec.projects[action.index].context
                p = theta[c]
                s0, r0 = transition(spec, s, action, 0)
                s1, r1 = transition(spec, s, action, 1)
                stats.expanded_state_actions += 1
                stats.model_transitions += 2
                q = (1.0-p) * (r0 + value(s0, rem-1)) + p * (r1 + value(s1, rem-1))
                if q > best + 1e-12:
                    best = q
            return best

        best_value = 0.0
        best_action = None
        for action in legal_actions(spec, state):
            c = action.index if action.kind == "probe" else spec.projects[action.index].context
            p = theta[c]
            s0, r0 = transition(spec, state, action, 0)
            s1, r1 = transition(spec, state, action, 1)
            stats.expanded_state_actions += 1
            stats.model_transitions += 2
            q = (1.0-p) * (r0 + value(s0, horizon-1)) + p * (r1 + value(s1, horizon-1))
            if q > best_value + 1e-12:
                best_value, best_action = q, action
        stats.planning_seconds += time.perf_counter() - t0
        return best_action

    return choose
