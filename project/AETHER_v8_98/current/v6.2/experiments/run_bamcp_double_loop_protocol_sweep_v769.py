#!/usr/bin/env python3
"""Development-only BAMCP Double-loop simulation-count sweep.

The paper specifies 10--10,000 simulations, epsilon=.5, c=3, 1000 real
steps, and a 0.25 s/step planning budget. This harness records actual per-step
planning time and undiscounted return. It is deliberately opt-in and does not
run confirmatory seeds. Python implementation and the AETHER rollout learning
rate/depth cap remain deviations from the authors' C++ implementation.
"""
from __future__ import annotations
import argparse, json, statistics, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether_v6.bamcp_double_loop_v764 import DoubleLoopSpec, true_step
from aether_v6.bamcp_double_loop_planner_v766 import DoubleLoopBAMCPPlanner
from aether_v6.bamcp_double_loop_paper_protocol_v769 import DoubleLoopReproductionConfig


def run(simulations: int, seed: int, steps: int, learning_rate: float, max_depth: int):
    cfg = DoubleLoopReproductionConfig(simulations=simulations)
    if not 1 <= steps <= cfg.steps: raise ValueError("steps must be in [1,1000]")
    planner = DoubleLoopBAMCPPlanner(rollout_learning_rate=learning_rate,
        gamma=cfg.gamma, rollout_epsilon=cfg.epsilon, exploration_constant=cfg.uct_c)
    state, rewards, times = 0, [], []
    for t in range(steps):
        start = time.perf_counter()
        action, diag = planner.plan(state, simulations=simulations,
                                    seed=seed + t, max_depth=max_depth)
        times.append(time.perf_counter()-start)
        nxt, reward = true_step(state, action)
        planner.observe_real_transition(state, action, nxt, reward)
        state = nxt
        rewards.append(reward)
    return {"simulations_per_decision":simulations,"seed":seed,"steps_executed":steps,
        "undiscounted_return":sum(rewards),"mean_planning_seconds_per_decision":statistics.mean(times),
        "p95_planning_seconds_per_decision":sorted(times)[max(0, int(.95*len(times))-1)],
        "within_paper_0_25s_per_step_cap":statistics.mean(times) <= .25,
        "learning_rate_aether_setting":learning_rate,"max_depth_aether_cap":max_depth}

if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--simulations",type=int,default=10)
    ap.add_argument("--seed",type=int,default=20261205)
    ap.add_argument("--steps",type=int,default=10,help="development default; paper protocol uses 1000")
    ap.add_argument("--learning-rate",type=float,default=.1)
    ap.add_argument("--max-depth",type=int,default=256)
    ap.add_argument("--output",type=Path)
    args=ap.parse_args()
    result=run(args.simulations,args.seed,args.steps,args.learning_rate,args.max_depth)
    result["classification"]="DEVELOPMENT_ONLY_NOT_CONFIRMATORY"
    result["paper_full_horizon_completed"]=args.steps==1000
    payload=json.dumps(result,indent=2,sort_keys=True)+"\n"
    if args.output: args.output.write_text(payload,encoding="utf-8")
    print(payload,end="")
