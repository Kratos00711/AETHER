"""BMPS-faithful one-parameter Beta-Bernoulli metalevel benchmark.

Implements Callaway et al.'s feature-linear metalevel policy and direct policy
search over its constrained weights. The single-parameter prediction problem
has VPI_sub == VPI, as noted in the paper, so the duplicate feature is omitted.
This is a canonical benchmark implementation, not a claim of general-domain BMPS.
"""
from __future__ import annotations
import math
import numpy as np
from scipy.integrate import quad
from scipy.special import beta as beta_fn
from scipy.stats import beta as beta_dist, norm
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel


def _validate_multi_state(alpha, beta, *, integer_counts=False):
    """Fail closed on malformed independent Beta-Bernoulli belief states."""
    a_raw = np.asarray(alpha)
    b_raw = np.asarray(beta)
    if a_raw.ndim != 1 or a_raw.size == 0 or b_raw.shape != a_raw.shape:
        raise ValueError("alpha and beta must be nonempty matching 1-D vectors")
    if (a_raw.dtype.kind == "b" or b_raw.dtype.kind == "b" or
            any(isinstance(x, (bool, np.bool_)) for x in np.asarray(alpha, dtype=object).flat) or
            any(isinstance(x, (bool, np.bool_)) for x in np.asarray(beta, dtype=object).flat)):
        raise ValueError("Beta shape parameters cannot be boolean")
    try:
        a = np.asarray(alpha, dtype=float)
        b = np.asarray(beta, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError("alpha and beta must contain numeric values") from exc
    if not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)) or np.any(a <= 0) or np.any(b <= 0):
        raise ValueError("all Beta shape parameters must be finite and positive")
    if integer_counts:
        if np.any(a != np.floor(a)) or np.any(b != np.floor(b)):
            raise ValueError("exact Bernoulli DP requires integer Beta counts")
        if np.any(a > np.iinfo(np.int64).max) or np.any(b > np.iinfo(np.int64).max):
            raise ValueError("Beta counts exceed supported integer range")
        return a.astype(np.int64), b.astype(np.int64)
    return a, b


def _validate_cost_horizon(cost, horizon):
    if isinstance(cost, (bool, np.bool_)):
        raise ValueError("cost must be a finite non-negative scalar")
    try:
        cost_value = float(cost)
    except (TypeError, ValueError) as exc:
        raise ValueError("cost must be a finite non-negative scalar") from exc
    if not np.isscalar(cost) or not np.isfinite(cost_value) or cost_value < 0:
        raise ValueError("cost must be a finite non-negative scalar")
    if not isinstance(horizon, (int, np.integer)) or isinstance(horizon, (bool, np.bool_)) or int(horizon) < 1:
        raise ValueError("horizon must be a positive integer")
    return cost_value, int(horizon)


def _validate_remaining(remaining):
    if not isinstance(remaining, (int, np.integer)) or isinstance(remaining, (bool, np.bool_)) or int(remaining) < 0:
        raise ValueError("remaining must be a non-negative integer")
    return int(remaining)


def _validate_bmps_weights(weights, horizon):
    try:
        w = np.asarray(weights, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError("weights must be four numeric values") from exc
    if w.shape != (4,) or not np.all(np.isfinite(w)):
        raise ValueError("weights must be four finite numeric values")
    if np.any(w[:3] < 0) or np.any(w[:3] > 1) or not np.isclose(w[:3].sum(), 1.0, rtol=0.0, atol=1e-8):
        raise ValueError("first three BMPS weights must lie on the unit simplex")
    if not 1.0 <= w[3] <= horizon:
        raise ValueError("cost weight must lie in [1, horizon]")
    return tuple(float(x) for x in w)


def terminal_value(alpha:float,beta:float)->float:
    p=alpha/(alpha+beta)
    return abs(2*p-1)

def vpi(alpha:float,beta:float)->float:
    z=quad(lambda x: abs(2*x-1)*beta_dist.pdf(x,alpha,beta),0,1,epsabs=1e-10,limit=200)[0]
    return max(0.0,z-terminal_value(alpha,beta))

def voi1(alpha:float,beta:float)->float:
    p=alpha/(alpha+beta); base=terminal_value(alpha,beta)
    after=p*terminal_value(alpha+1,beta)+(1-p)*terminal_value(alpha,beta+1)
    return max(0.0,after-base)

def bmps_features(alpha:float,beta:float,cost:float):
    return voi1(alpha,beta),vpi(alpha,beta),cost

def bmps_voc(alpha:float,beta:float,cost:float,weights:tuple[float,float],*,horizon:int=30):
    """w1*VOI1 + w2*VPI - w4*cost; w1+w2=1, w4 in [1,h]."""
    w1,w4=weights
    if not (0<=w1<=1 and 1<=w4<=horizon): raise ValueError('BMPS weight constraints violated')
    x,y,c=bmps_features(alpha,beta,cost)
    return w1*x+(1-w1)*y-w4*c

def run_episode(seed:int,weights:tuple[float,float],*,horizon:int=30,cost:float=.01,
                prior:tuple[float,float]=(1.,1.)):
    """Run the one-parameter paper task with h total metalevel actions.

    The final metalevel action is the mandatory stop/predict action, so at
    most h-1 computations may be performed.
    """
    if not isinstance(horizon,(int,np.integer)) or horizon<1:
        raise ValueError('horizon must be an integer >= 1')
    rng=np.random.default_rng(seed); theta=float(rng.beta(*prior)); a,b=prior; spent=0.; n=0
    max_computations=horizon-1
    while n<max_computations and bmps_voc(a,b,cost,weights,horizon=horizon)>0:
        y=int(rng.random()<theta); a+=y; b+=1-y; spent+=cost; n+=1
    guess=int(a>=b)
    correct=1.0 if ((guess==1 and theta>=.5) or (guess==0 and theta<.5)) else -1.0
    # Metalevel reward is ±1 for the terminal prediction, minus computation costs.
    return correct-spent,n

def tune_bmps_bo(dev_seeds,*,horizon=30,cost=.01,iterations=30,seed=0):
    """Small GP expected-improvement BO over BMPS's two free weights."""
    rng=np.random.default_rng(seed); X=[]; y=[]
    def objective(w):
        return float(np.mean([run_episode(int(s),(float(w[0]),float(w[1])),horizon=horizon,cost=cost)[0] for s in dev_seeds]))
    # Initial space-filling design, then GP expected-improvement proposals.
    for _ in range(min(8,iterations)):
        x=np.array([rng.uniform(0,1),rng.uniform(1,horizon)])
        X.append(x); y.append(objective(x))
    for _ in range(max(0,iterations-len(X))):
        gp=GaussianProcessRegressor(kernel=ConstantKernel(1.0)*Matern(nu=2.5)+WhiteKernel(1e-5),
                                    normalize_y=True,random_state=seed,n_restarts_optimizer=1)
        gp.fit(np.asarray(X),np.asarray(y))
        cand=np.column_stack([rng.uniform(0,1,512),rng.uniform(1,horizon,512)])
        mu,sd=gp.predict(cand,return_std=True); best=max(y); z=(mu-best-1e-3)/np.maximum(sd,1e-12)
        ei=(mu-best-1e-3)*norm.cdf(z)+sd*norm.pdf(z)
        x=cand[int(np.argmax(ei))]; X.append(x); y.append(objective(x))
    i=int(np.argmax(y)); return {'weights':tuple(map(float,X[i])),'score':float(y[i]),
                                  'trials':len(X),'X':np.asarray(X).tolist(),'scores':y}

# ---------------------------------------------------------------------------
# Canonical multi-option Bernoulli metalevel probability model (Callaway et al.)

def bmps_multi_features(alpha,beta,cost:float,*,mc_samples=20000,seed=0):
    """Return VOI1_i, global VPI, and VPI_sub_i for independent Beta arms."""
    a,b=_validate_multi_state(alpha,beta)
    if not isinstance(mc_samples,(int,np.integer)) or mc_samples<2:
        raise ValueError('mc_samples must be an integer >= 2')
    mu=a/(a+b); base=float(mu.max()); k=len(a)
    voi=np.zeros(k)
    for i in range(k):
        p=mu[i]; succ=mu.copy(); fail=mu.copy()
        succ[i]=(a[i]+1)/(a[i]+b[i]+1); fail[i]=a[i]/(a[i]+b[i]+1)
        voi[i]=p*succ.max()+(1-p)*fail.max()-base
    rng=np.random.default_rng(seed); draws=rng.beta(a,b,size=(mc_samples,k))
    # VPI is E[max_i theta_i] - max_i E[theta_i].  Do not clip
    # each Monte Carlo draw: that instead estimates an expected positive part
    # and systematically overstates VPI.
    vpi=float(draws.max(axis=1).mean()-base)
    vpisub=np.zeros(k)
    for i in range(k):
        other=float(np.max(np.delete(mu,i))) if k>1 else 0.0
        vpisub[i]=np.maximum(draws[:,i],other).mean()-base
    # Preserve raw Monte-Carlo estimates.  The population VPI quantities are
    # non-negative, but finite-sample estimates can be negative; clipping them
    # would introduce a positive bias, especially near zero.
    return voi,vpi,vpisub


def bmps_multi_feature_diagnostics(alpha,beta,cost:float,*,mc_samples=20000,seed=0):
    """BMPS features plus Monte-Carlo standard errors for VPI and VPI_sub.

    The estimates are deliberately untruncated.  Standard errors are computed
    from the same posterior draws used for the feature estimates.
    """
    a,b=_validate_multi_state(alpha,beta)
    if not isinstance(mc_samples,(int,np.integer)) or mc_samples<2:
        raise ValueError('mc_samples must be an integer >= 2')
    mu=a/(a+b); base=float(mu.max()); k=len(a)
    voi=np.zeros(k)
    for i in range(k):
        p=mu[i]; succ=mu.copy(); fail=mu.copy()
        succ[i]=(a[i]+1)/(a[i]+b[i]+1); fail[i]=a[i]/(a[i]+b[i]+1)
        voi[i]=p*succ.max()+(1-p)*fail.max()-base
    draws=np.random.default_rng(seed).beta(a,b,size=(mc_samples,k))
    vpi_draws=draws.max(axis=1)-base
    vpisub_draws=np.column_stack([
        np.maximum(draws[:,i], float(np.max(np.delete(mu,i))) if k>1 else 0.)-base
        for i in range(k)
    ])
    return {
        'voi1':voi,
        'vpi':float(vpi_draws.mean()),
        'vpi_se':float(vpi_draws.std(ddof=1)/math.sqrt(mc_samples)),
        'vpi_sub':vpisub_draws.mean(axis=0),
        'vpi_sub_se':vpisub_draws.std(axis=0,ddof=1)/math.sqrt(mc_samples),
        'mc_samples':int(mc_samples),
        'seed':int(seed),
    }

def bmps_multi_voc(alpha,beta,cost:float,weights,*,mc_samples=20000,seed=0,horizon=25):
    cost,horizon=_validate_cost_horizon(cost,horizon)
    w1,w2,w3,w4=_validate_bmps_weights(weights,horizon)
    voi,vpi_all,vpi_sub=bmps_multi_features(alpha,beta,cost,mc_samples=mc_samples,seed=seed)
    return w1*voi+w2*vpi_all+w3*vpi_sub-w4*cost

def bmps_multi_action(alpha,beta,cost,weights,*,mc_samples=20000,seed=0,horizon=25):
    scores=bmps_multi_voc(alpha,beta,cost,weights,mc_samples=mc_samples,seed=seed,horizon=horizon)
    i=int(np.argmax(scores))
    return (i if scores[i]>0 else None),scores

def exact_meta_dp(alpha,beta,cost:float,horizon:int,*,max_states:int|None=None):
    """Exact DP with h total metalevel actions (last action is stop).

    Therefore the recursion permits at most h-1 computation actions. An
    optional memoized-state cap fails closed before expanding beyond the
    caller's declared memory/work envelope; it does not return an approximation.
    """
    cost,horizon=_validate_cost_horizon(cost,horizon)
    if max_states is not None and (isinstance(max_states,(bool,np.bool_)) or
            not isinstance(max_states,(int,np.integer)) or int(max_states)<1):
        raise ValueError("max_states must be a positive integer or None")
    max_states=None if max_states is None else int(max_states)
    a_arr,b_arr=_validate_multi_state(alpha,beta,integer_counts=True)
    a0=tuple(map(int,a_arr)); b0=tuple(map(int,b_arr)); k=len(a0)
    cache = {}
    in_progress = set()
    cache_hits = 0
    def value(a,b,rem):
        nonlocal cache_hits
        key = (a, b, rem)
        if key in cache:
            cache_hits += 1
            return cache[key]
        # Reserve a state before descending recursively. An lru_cache size
        # check inside the wrapped function misses active recursion frames,
        # allowing a nominal cap to be exceeded by the entire call stack.
        if max_states is not None and len(cache) + len(in_progress) >= max_states:
            raise RuntimeError(f"exact DP memoized-state cap exceeded: {max_states}")
        in_progress.add(key)
        try:
            stop=max(ai/(ai+bi) for ai,bi in zip(a,b))
            best=stop
            if rem > 0:
                for i in range(k):
                    p=a[i]/(a[i]+b[i]); aa=list(a); bb=list(b); aa[i]+=1
                    q1=value(tuple(aa),b,rem-1); aa[i]-=1; bb[i]+=1
                    q0=value(a,tuple(bb),rem-1)
                    q=-cost+p*q1+(1-p)*q0
                    best=max(best,q)
            cache[key] = best
            return best
        finally:
            in_progress.remove(key)
    result_value=value(a0,b0,horizon-1)
    stop_value=max(ai/(ai+bi) for ai,bi in zip(a0,b0))
    best_action=None  # STOP is preferred on exact ties.
    best_action_value=stop_value
    if horizon > 1:
        for i in range(k):
            p=a0[i]/(a0[i]+b0[i]); aa=list(a0); bb=list(b0); aa[i]+=1
            q1=value(tuple(aa),b0,horizon-2); aa[i]-=1; bb[i]+=1
            q0=value(a0,tuple(bb),horizon-2)
            q=-cost+p*q1+(1-p)*q0
            if q > best_action_value:
                best_action_value=q
                best_action=i
    states=len(cache)
    return {'value':result_value,'optimal_action':best_action,
            'action_label':'STOP' if best_action is None else f'COMPUTE_ARM_{best_action}',
            'stop_value':stop_value,'best_computation_value':best_action_value if best_action is not None else None,
            'states':states,'cache_hits':cache_hits,
            'cache_misses':states,'max_computations':horizon-1,
            'total_horizon':horizon,'max_states':max_states}

def run_bmps_multi_episode(seed,weights,*,arms=3,horizon=25,cost=.02,mc_samples=4000,
                           derived_uint32_handoff=None):
    """Run multi-option BMPS with h total actions; action h is STOP."""
    cost,horizon=_validate_cost_horizon(cost,horizon)
    weights=_validate_bmps_weights(weights,horizon)
    # Domain-separated random streams: latent world, object-level outcomes,
    # and posterior-feature Monte Carlo must not share a PRNG stream.
    if not isinstance(seed, (int, np.integer)) or int(seed) < 0:
        raise ValueError('seed must be a non-negative integer')
    if not isinstance(arms, (int, np.integer)) or arms < 2:
        raise ValueError('arms must be an integer >= 2')
    if not np.isfinite(cost) or cost < 0:
        raise ValueError('cost must be finite and non-negative')
    if not isinstance(mc_samples, (int, np.integer)) or mc_samples < 2:
        raise ValueError('mc_samples must be an integer >= 2')
    if derived_uint32_handoff is not None and not callable(derived_uint32_handoff):
        raise TypeError('derived_uint32_handoff must be callable or None')
    world_ss, outcome_ss, feature_ss = np.random.SeedSequence(int(seed)).spawn(3)
    world_rng=np.random.default_rng(world_ss)
    outcome_rng=np.random.default_rng(outcome_ss)
    feature_rng=np.random.default_rng(feature_ss)
    theta=world_rng.beta(1.,1.,size=arms)
    alpha=np.ones(arms); beta=np.ones(arms); spent=0.; n=0
    max_computations=horizon-1
    while n<max_computations:
        feature_seed=int(feature_rng.integers(0, 2**32, dtype=np.uint32))
        if derived_uint32_handoff is not None:
            # Register each narrowing handoff before it reaches the legacy
            # integer-seeded feature API.
            derived_uint32_handoff(feature_seed, n)
        action,_=bmps_multi_action(alpha,beta,cost,weights,mc_samples=mc_samples,
                                   seed=feature_seed,horizon=horizon)
        if action is None: break
        y=int(outcome_rng.random()<theta[action]); alpha[action]+=y; beta[action]+=1-y
        spent+=cost; n+=1
    chosen=int(np.argmax(alpha/(alpha+beta)))
    return float(theta[chosen]-spent),n,chosen

def tune_bmps_multi_bo(dev_seeds,*,arms=3,horizon=25,cost=.02,iterations=30,seed=0,mc_samples=3000):
    """GP-BO for canonical multi-option BMPS simplex weights and cost weight."""
    rng=np.random.default_rng(seed); X=[]; scores=[]
    def unpack(x):
        w1=float(x[0]); w2=float(x[1])*(1-w1); w3=1-w1-w2; return (w1,w2,w3,float(x[2]))
    def objective(x):
        w=unpack(x)
        return float(np.mean([run_bmps_multi_episode(int(s),w,arms=arms,horizon=horizon,
                    cost=cost,mc_samples=mc_samples)[0] for s in dev_seeds]))
    for _ in range(min(10,iterations)):
        x=np.array([rng.uniform(0,1),rng.uniform(0,1),rng.uniform(1,horizon)])
        X.append(x); scores.append(objective(x))
    for _ in range(max(0,iterations-len(X))):
        gp=GaussianProcessRegressor(kernel=ConstantKernel(1.0)*Matern(nu=2.5)+WhiteKernel(1e-5),
                                    normalize_y=True,random_state=seed,n_restarts_optimizer=1)
        gp.fit(np.asarray(X),np.asarray(scores))
        cand=np.column_stack([rng.uniform(0,1,512),rng.uniform(0,1,512),rng.uniform(1,horizon,512)])
        mu,sd=gp.predict(cand,return_std=True); z=(mu-max(scores)-1e-3)/np.maximum(sd,1e-12)
        ei=(mu-max(scores)-1e-3)*norm.cdf(z)+sd*norm.pdf(z)
        x=cand[int(np.argmax(ei))]; X.append(x); scores.append(objective(x))
    i=int(np.argmax(scores))
    return {'weights':unpack(X[i]),'score':float(scores[i]),'trials':len(X),
            'X':np.asarray(X).tolist(),'scores':scores}

def exact_meta_action(alpha,beta,cost:float,remaining:int):
    try:
        cost = float(cost)
    except (TypeError, ValueError) as exc:
        raise ValueError("cost must be a finite non-negative scalar") from exc
    if not np.isscalar(cost) or not np.isfinite(cost) or cost < 0:
        raise ValueError("cost must be a finite non-negative scalar")
    remaining=_validate_remaining(remaining)
    a_arr,b_arr=_validate_multi_state(alpha,beta,integer_counts=True)
    from functools import lru_cache
    a0=tuple(map(int,a_arr)); b0=tuple(map(int,b_arr)); k=len(a0)
    @lru_cache(None)
    def val(a,b,rem):
        stop=max(ai/(ai+bi) for ai,bi in zip(a,b))
        if rem==0:return stop
        best=stop
        for i in range(k):
            p=a[i]/(a[i]+b[i]); aa=list(a); bb=list(b); aa[i]+=1
            q1=val(tuple(aa),b,rem-1); aa[i]-=1; bb[i]+=1
            q0=val(a,tuple(bb),rem-1)
            best=max(best,-cost+p*q1+(1-p)*q0)
        return best
    stop=max(ai/(ai+bi) for ai,bi in zip(a0,b0)); best=stop; best_action=None
    if remaining:
        for i in range(k):
            p=a0[i]/(a0[i]+b0[i]); aa=list(a0); bb=list(b0); aa[i]+=1
            q1=val(tuple(aa),b0,remaining-1); aa[i]-=1; bb[i]+=1
            q0=val(a0,tuple(bb),remaining-1); q=-cost+p*q1+(1-p)*q0
            if q>best: best=q; best_action=i
    return best_action,best

def run_meta_episode(seed,method,*,arms=3,horizon=25,cost=.02,weights=None,mc_samples=3000):
    """Evaluate a policy with h total metalevel actions; final action is STOP."""
    if not isinstance(horizon,(int,np.integer)) or horizon<1:
        raise ValueError('horizon must be an integer >= 1')
    rng=np.random.default_rng(seed); theta=rng.beta(1.,1.,size=arms)
    alpha=np.ones(arms); beta=np.ones(arms); spent=0.; n=0
    max_computations=horizon-1
    while n<max_computations:
        if method=='bmps':
            if weights is None: raise ValueError('BMPS weights required')
            action,_=bmps_multi_action(alpha,beta,cost,weights,mc_samples=mc_samples,
                                       seed=(seed+n*7919)&0xffffffff,horizon=horizon)
        elif method=='meta_greedy':
            voi,_,_=bmps_multi_features(alpha,beta,cost,mc_samples=mc_samples,seed=seed+n)
            i=int(np.argmax(voi-cost)); action=i if voi[i]>cost else None
        elif method=='exact':
            action,_=exact_meta_action(alpha,beta,cost,max_computations-n)
        elif method=='blinkered':
            action,_=blinkered_action(alpha,beta,cost,max_computations-n)
        elif method=='full': action=int(n%arms)
        else: raise ValueError(method)
        if action is None: break
        y=int(rng.random()<theta[action]); alpha[action]+=y; beta[action]+=1-y
        spent+=cost; n+=1
    chosen=int(np.argmax(alpha/(alpha+beta)))
    return float(theta[chosen]-spent),n,chosen

def blinkered_action(alpha,beta,cost:float,remaining:int):
    """Hay et al. blinkered decomposition for independent Bernoulli options.

    For each option i, solve a subproblem that may only compute about i while
    all competing options retain their current posterior-mean values. Choose
    the best first computation across these independent subproblems or stop.
    """
    try:
        cost = float(cost)
    except (TypeError, ValueError) as exc:
        raise ValueError("cost must be a finite non-negative scalar") from exc
    if not np.isscalar(cost) or not np.isfinite(cost) or cost < 0:
        raise ValueError("cost must be a finite non-negative scalar")
    remaining=_validate_remaining(remaining)
    a_arr,b_arr=_validate_multi_state(alpha,beta,integer_counts=True)
    from functools import lru_cache
    a0=tuple(map(int,a_arr)); b0=tuple(map(int,b_arr)); k=len(a0)
    stop=max(a/(a+b) for a,b in zip(a0,b0)); best=stop; chosen=None
    for i in range(k):
        other=max((a0[j]/(a0[j]+b0[j]) for j in range(k) if j!=i),default=0.)
        @lru_cache(None)
        def sub(ai,bi,rem):
            stop_i=max(other,ai/(ai+bi))
            if rem==0:return stop_i
            p=ai/(ai+bi)
            q=-cost+p*sub(ai+1,bi,rem-1)+(1-p)*sub(ai,bi+1,rem-1)
            return max(stop_i,q)
        p=a0[i]/(a0[i]+b0[i])
        q=-cost+p*sub(a0[i]+1,b0[i],remaining-1)+(1-p)*sub(a0[i],b0[i]+1,remaining-1)
        if q>best: best=q; chosen=i
    return chosen,best


def terminal_reward_metrics(alpha, beta, theta):
    """Return distinct evaluator metrics for a terminal multi-arm decision.

    The selected arm is determined solely by the public posterior mean. The
    posterior-expected score is its posterior mean; the latent-world score is
    the evaluator-only true mean of that same selected arm. No sampled terminal
    Bernoulli reward is generated or conflated with either expectation.
    """
    a, b = _validate_multi_state(alpha, beta, integer_counts=False)
    t = np.asarray(theta, dtype=float)
    if t.ndim != 1 or t.shape != a.shape or not np.all(np.isfinite(t)):
        raise ValueError("theta must be a finite vector matching the posterior")
    if np.any(t < 0.0) or np.any(t > 1.0):
        raise ValueError("theta entries must lie in [0, 1]")
    means = a / (a + b)
    selected = int(np.argmax(means))
    return {
        "selected_arm": selected,
        "posterior_expected_reward": float(means[selected]),
        "latent_world_expected_reward": float(t[selected]),
        "reward_semantics": "two_expectations_for_same_posterior_selected_arm; no_sampled_terminal_reward",
        "policy_information": "alpha,beta",
        "evaluator_only_information": "theta",
    }
