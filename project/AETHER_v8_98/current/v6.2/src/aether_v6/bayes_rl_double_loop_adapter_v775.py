"""Double-loop posterior adapter for independent BEB/SBOSS/BFS3 ports, v7.75."""
from __future__ import annotations
from .bamcp_double_loop_v764 import STATE_COUNT,ACTION_COUNT,DIRICHLET_COMPONENT_ALPHA,TRUE_TRANSITIONS,transition_reward
from .bayes_rl_reference_baselines_v774 import DirichletTabularPosterior


def make_double_loop_posterior(*, counts=None) -> DirichletTabularPosterior:
    alpha=DIRICHLET_COMPONENT_ALPHA
    prior=[[[alpha for _ in range(STATE_COUNT)] for _ in range(ACTION_COUNT)] for _ in range(STATE_COUNT)]
    rewards=[[[transition_reward(s,a,nxt) for nxt in range(STATE_COUNT)] for a in range(ACTION_COUNT)] for s in range(STATE_COUNT)]
    return DirichletTabularPosterior(prior,rewards,counts=counts)


def true_double_loop_step(state:int,action:int):
    return TRUE_TRANSITIONS[state][action]
