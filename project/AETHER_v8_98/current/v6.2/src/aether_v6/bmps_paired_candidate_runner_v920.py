"""Paired development runner for BMPS and the candidate AETHER adapter.

Uses shared latent Beta(1,1) worlds and pre-generated per-arm potential
Bernoulli streams. This is development infrastructure, not a confirmatory
protocol. Both policies receive identical observable priors, costs and
horizon; evaluator-only latent means are used only for terminal scoring.
"""
from __future__ import annotations
import numpy as np
from .bmps import bmps_multi_action
from .aether_bmps_adapter_v919 import choose_aether_bmps_action


def run_paired_development_episode(seed: int, *, arms: int = 3,
        horizon: int = 8, cost: float = 0.02, bmps_weights=(1/3,1/3,1/3,1.0),
        mc_samples: int = 2048, aether_mc_samples: int = 2048):
    if isinstance(seed, (bool,np.bool_)) or not isinstance(seed,(int,np.integer)) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if isinstance(arms,(bool,np.bool_)) or not isinstance(arms,(int,np.integer)) or arms < 2:
        raise ValueError("arms must be an integer >= 2")
    if isinstance(horizon,(bool,np.bool_)) or not isinstance(horizon,(int,np.integer)) or horizon < 1:
        raise ValueError("horizon must be a positive integer")
    if not np.isfinite(cost) or cost <= 0:
        raise ValueError("cost must be finite and positive")
    root=np.random.SeedSequence(int(seed))
    world_ss, potential_ss, bmps_ss, aether_ss=root.spawn(4)
    theta=np.random.default_rng(world_ss).beta(1.,1.,size=int(arms))
    # Pre-generate potential outcomes by arm and pull index. The same
    # potential stream is consumed by either policy when it samples that arm.
    potential_rng=np.random.default_rng(potential_ss)
    potential=potential_rng.random((int(arms),int(horizon))) < theta[:,None]

    def run_one(method):
        alpha=np.ones(int(arms)); beta=np.ones(int(arms))
        pulls=np.zeros(int(arms),dtype=int); n=0; spent=0.
        ss=bmps_ss if method=="bmps" else aether_ss
        decision_rng=np.random.default_rng(ss)
        while n < int(horizon)-1:
            decision_seed=int(decision_rng.integers(0,2**32,dtype=np.uint32))
            if method=="bmps":
                action,_=bmps_multi_action(alpha,beta,float(cost),bmps_weights,
                    mc_samples=int(mc_samples),seed=decision_seed,horizon=int(horizon))
            else:
                out=choose_aether_bmps_action(alpha,beta,float(cost),
                    int(horizon)-1-n,mc_samples=int(aether_mc_samples),seed=decision_seed)
                action=out.action
            if action is None: break
            arm=int(action)
            if arm<0 or arm>=int(arms): raise RuntimeError("policy returned illegal arm")
            j=int(pulls[arm])
            y=int(potential[arm,j])
            pulls[arm]+=1; alpha[arm]+=y; beta[arm]+=1-y
            n+=1; spent+=float(cost)
        chosen=int(np.argmax(alpha/(alpha+beta)))
        # Latent theta is evaluator-only; never passed to either policy.
        return {"net_reward":float(theta[chosen]-spent),"computations":n,
                "chosen_arm":chosen,"posterior_alpha":alpha.tolist(),
                "posterior_beta":beta.tolist(),"pulls_per_arm":pulls.tolist(),
                "cost_spent":spent}
    return {"seed":int(seed),"bmps":run_one("bmps"),
            "aether_candidate":run_one("aether"),
            "shared_world":True,"shared_per_arm_potential_outcomes":True,
            "classification":"development_pairing_smoke_not_confirmatory"}
