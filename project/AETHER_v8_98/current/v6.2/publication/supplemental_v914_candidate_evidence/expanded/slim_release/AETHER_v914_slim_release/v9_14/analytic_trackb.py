"""Exact (closed-form / full-enumeration) quantities for the Track B v4 parity-chain testbed.

Mirrors the corrected replication (publication/v9_13_independent_scientific_audit) but with
free parameters, so effects can be reported as exact values rather than Monte Carlo estimates.
"""
from __future__ import annotations
from itertools import product

DEFAULT = dict(qh=0.99, ql=0.51, sens=0.95, cost=0.03, stakes=(1.0, 1.1, 0.9, 1.2),
               slots=3, prior_high=0.5, signal_weight=0.5)


def bias(q): return 2.0 * q - 1.0
def parity_accuracy(q): return 0.5 + 0.5 * bias(q) ** 2          # two independent noisy bits, parity decision


def posterior_high(pos, sens=0.95, prior_high=0.5):
    if pos:
        num = prior_high * sens; den = num + (1 - prior_high) * (1 - sens)
    else:
        num = prior_high * (1 - sens); den = num + (1 - prior_high) * sens
    return num / den


def p_screen_positive(sens=0.95, prior_high=0.5): return prior_high * sens + (1 - prior_high) * (1 - sens)
def terminal_accuracy(p_high, qh, ql): return p_high * parity_accuracy(qh) + (1 - p_high) * parity_accuracy(ql)


def single_project(qh=0.99, ql=0.51, prior_high=0.5, **_):
    v_ba = prior_high * parity_accuracy(qh) + (1 - prior_high) * parity_accuracy(ql)   # full plan, screen averaged out
    return {"V_BA": v_ba, "V_B1": 0.5, "V_depth2": 0.5, "V_PI": 1.0, "EVPI": 1.0 - v_ba,
            "R_comp": v_ba - 0.5, "R_total": 0.5}


def adaptive_stopping(qh=0.99, ql=0.51, sens=0.95, cost=0.03, prior_high=0.5, **_):
    ppos = p_screen_positive(sens, prior_high); adaptive = 0.0; cont_prob = 0.0; adv3 = 0.0
    for pos, pr in ((True, ppos), (False, 1 - ppos)):
        full = terminal_accuracy(posterior_high(pos, sens, prior_high), qh, ql)
        stop, cont = 0.5 - cost, full - 3 * cost
        adaptive += pr * max(stop, cont); adv3 += pr * max(stop - cont, 0.0)
        cont_prob += pr * (cont > stop)
    v_ba = single_project(qh, ql, prior_high)["V_BA"]
    fixed = {0: 0.5, 1: 0.5 - cost, 2: 0.5 - 2 * cost, 3: v_ba - 3 * cost}
    best = max(fixed, key=fixed.get)
    return {"adaptive_net": adaptive, "fixed_nets": fixed, "best_fixed_budget": best,
            "best_fixed_net": fixed[best], "advantage_vs_best_fixed": adaptive - fixed[best],
            "advantage_vs_fixed3": adv3, "p_continue": cont_prob,
            "expected_queries": 1 + 2 * cont_prob}


def _sel(scores, slots):
    return tuple(x[2] for x in sorted(scores, reverse=True)[:slots])


def allocation_choice_sets(pos, qh, ql, sens, stakes, slots, signal_weight, prior_high):
    prior = 0.5 * (prior_high * bias(qh) ** 2 + (1 - prior_high) * bias(ql) ** 2)
    dyn_scores, fixed_scores = [], []
    for i, (s, stake) in enumerate(zip(pos, stakes)):
        p = posterior_high(s, sens, prior_high)
        post = 0.5 * (p * bias(qh) ** 2 + (1 - p) * bias(ql) ** 2)
        dyn_scores.append((stake * ((1 - signal_weight) * prior + signal_weight * post), -i, i))
        fixed_scores.append((stake * prior, -i, i))
    return {"dynamic": _sel(dyn_scores, slots), "equal_split": (0, 1), "pair_aware_fixed": _sel(fixed_scores, slots)}


def _returns(high, completed, qh, ql, stakes):
    den = sum(stakes); ch = set(completed)
    return sum(st * (0.5 + (0.5 * bias(qh if high[i] else ql) ** 2 if i in ch else 0.0))
               for i, st in enumerate(stakes)) / den


def allocation_exact(qh=0.99, ql=0.51, sens=0.95, stakes=(1.0, 1.1, 0.9, 1.2), slots=3,
                     prior_high=0.5, signal_weight=0.5, **_):
    n = len(stakes); out = {"dynamic": 0.0, "equal_split": 0.0, "pair_aware_fixed": 0.0, "oracle": 0.0}
    for high in product((False, True), repeat=n):
        ph = 1.0
        for h in high: ph *= prior_high if h else 1 - prior_high
        oracle = _sel([(stakes[i] * 0.5 * bias(qh if h else ql) ** 2, -i, i) for i, h in enumerate(high)], slots)
        for pos in product((False, True), repeat=n):
            pp = 1.0
            for h, s in zip(high, pos): pp *= (sens if h else 1 - sens) if s else (1 - sens if h else sens)
            w = ph * pp
            sets = allocation_choice_sets(pos, qh, ql, sens, stakes, slots, signal_weight, prior_high)
            for k, comp in sets.items(): out[k] += w * _returns(high, comp, qh, ql, stakes)
            out["oracle"] += w * _returns(high, oracle, qh, ql, stakes)
    out["dynamic_minus_equal"] = out["dynamic"] - out["equal_split"]
    out["dynamic_minus_pair_aware_fixed"] = out["dynamic"] - out["pair_aware_fixed"]
    out["pair_aware_fixed_minus_equal"] = out["pair_aware_fixed"] - out["equal_split"]
    out["oracle_minus_equal"] = out["oracle"] - out["equal_split"]
    return out
