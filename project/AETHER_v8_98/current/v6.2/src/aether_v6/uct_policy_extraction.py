"""Explicit UCT policy extraction and fallback diagnostics (v6.32)."""
from __future__ import annotations
import numpy as np


def extract_uct_policy(sampler, leaf_key, *, fallback='left', seed=0):
    """Extract statewise greedy empirical-Q policy below a PST candidate.

    Unvisited states are handled explicitly: LEFT, seeded random, or RIGHT.
    Returns (policy, diagnostics). This is a diagnostic extraction, not a
    claim that empirical action values are unbiased or that fallback is optimal.
    """
    if fallback not in ('left', 'right', 'random'):
        raise ValueError("fallback must be 'left', 'right', or 'random'")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError('seed must be an integer')
    prefix, action = leaf_key
    if action not in ('LEFT', 'RIGHT') or len(prefix) != sampler.pst_height:
        raise ValueError('invalid leaf_key for sampler')
    first = '0' if action == 'LEFT' else '1'
    other = '1' if first == '0' else '0'
    successors = {prefix + first, prefix + other}
    policy, visited_states, visited_actions = {}, 0, 0
    visited_state_keys, state_visit_counts = [], {}
    for (successor, remaining), tree in sampler._trees.items():
        if successor not in successors:
            continue
        for (state, rem), node in tree.nodes.items():
            if rem != sampler.env.config.depth - len(state):
                continue
            if len(state) < len(successor) or not state.startswith(successor):
                continue
            valid = [a for a in node.actions if node.action_visits[a] > 0]
            if valid:
                policy[state] = max(valid, key=lambda a: node.action_value_sum[a] / node.action_visits[a])
                visited_states += 1
                visited_state_keys.append(state)
                state_visit_counts[state] = int(node.visits)
                visited_actions += len(valid)
    rng = np.random.default_rng(seed)
    fallback_states = 0
    for depth in range(sampler.env.config.depth):
        for i in range(2**depth):
            state = format(i, f'0{depth}b') if depth else ''
            if state in policy:
                continue
            if not any(state.startswith(s) for s in successors):
                continue
            fallback_states += 1
            policy[state] = ('LEFT' if fallback == 'left' else
                             'RIGHT' if fallback == 'right' else
                             ('LEFT' if rng.integers(2) == 0 else 'RIGHT'))
    expected_states = sum(1 for d in range(sampler.env.config.depth)
                          for i in range(2**d)
                          if (format(i, f'0{d}b') if d else '') .startswith(tuple(successors)))
    return policy, {
        'fallback': fallback, 'fallback_seed': seed,
        'visited_states': visited_states, 'fallback_states': fallback_states,
        'represented_states': visited_states + fallback_states,
        'visited_action_estimates': visited_actions,
        'fallback_fraction': fallback_states / max(1, visited_states + fallback_states),
        'expected_reachable_states': expected_states,
        'visited_state_keys': sorted(visited_state_keys),
        'state_visit_counts': dict(sorted(state_visit_counts.items())),
    }
