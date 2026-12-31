"""Statistical guardrails for paired BBRL benchmark analyses (v8.29-v8.50).

This is an AETHER-side analysis utility, not a reconstruction of the original
BBRL C++ exporter. The independent inferential unit is an MDP whenever one
score per sampled MDP is the declared design. Repeated trajectories require
an explicitly clustered analysis and are never silently treated as iid MDPs.
"""
from __future__ import annotations
import hashlib, json, math, random
from collections import Counter
from statistics import NormalDist, mean, stdev

SCHEMA = "aether.bbrl.statistical_guardrails.v829_v850"


def _finite_vector(values, name="values", minimum=1):
    xs = [float(x) for x in values]
    if len(xs) < minimum:
        raise ValueError(f"{name} requires at least {minimum} values")
    if not all(math.isfinite(x) for x in xs):
        raise ValueError(f"{name} must contain only finite values")
    return xs


def audit_observation_hierarchy(records, *, declared_unit="mdp", allow_repeated_trajectories=False):
    """Audit nesting and repeated observations; never silently pseudo-replicate."""
    if declared_unit not in {"mdp", "trajectory"}:
        raise ValueError("declared_unit must be 'mdp' or 'trajectory'")
    rows = list(records)
    if not rows: raise ValueError("records must not be empty")
    required = {"mdp_id", "trajectory_id", "algorithm", "return"}
    for i, row in enumerate(rows):
        if not isinstance(row, dict) or not required.issubset(row):
            raise ValueError(f"record {i} must contain {sorted(required)}")
        if not math.isfinite(float(row["return"])):
            raise ValueError(f"record {i} return must be finite")
    by_method = {}
    for row in rows:
        by_method.setdefault(str(row["algorithm"]), []).append(row)
    method_summary = {}
    violations = []
    for method, group in sorted(by_method.items()):
        mdps = [str(r["mdp_id"]) for r in group]
        trajectories = [(str(r["mdp_id"]), str(r["trajectory_id"])) for r in group]
        repeated_mdps = sorted(k for k, v in Counter(mdps).items() if v > 1)
        duplicate_pairs = sorted(k for k, v in Counter(trajectories).items() if v > 1)
        if duplicate_pairs:
            violations.append({"algorithm": method, "type": "duplicate_mdp_trajectory", "keys": duplicate_pairs})
        if declared_unit == "mdp" and repeated_mdps and not allow_repeated_trajectories:
            violations.append({"algorithm": method, "type": "repeated_mdp_pseudoreplication_risk", "mdp_ids": repeated_mdps})
        method_summary[method] = {"rows": len(group), "unique_mdps": len(set(mdps)), "unique_mdp_trajectory_pairs": len(set(trajectories)), "repeated_mdp_ids": repeated_mdps}
    return {"schema": SCHEMA, "declared_inferential_unit": declared_unit, "methods": method_summary,
            "violations": violations, "admission": "PASS" if not violations else "FAIL_CLOSED",
            "interpretation": "Repeated trajectories are nested within MDPs; use MDP-clustered summaries or a declared hierarchical model."}


def paired_differences(method_a, method_b, *, direction="a_minus_b"):
    """Align outcomes by MDP key and fail on unmatched or duplicate keys."""
    if direction not in {"a_minus_b", "b_minus_a"}:
        raise ValueError("direction must be a_minus_b or b_minus_a")
    def index(rows, label):
        out = {}
        for row in rows:
            key = str(row["mdp_id"])
            if key in out: raise ValueError(f"duplicate MDP key in {label}: {key}")
            value = float(row["return"])
            if not math.isfinite(value): raise ValueError(f"non-finite return in {label}: {key}")
            out[key] = value
        return out
    a, b = index(method_a, "A"), index(method_b, "B")
    if set(a) != set(b):
        raise ValueError(f"paired MDP sets differ: only_A={sorted(set(a)-set(b))}, only_B={sorted(set(b)-set(a))}")
    keys = sorted(a)
    if not keys: raise ValueError("at least one paired MDP is required")
    diffs = [a[k]-b[k] if direction == "a_minus_b" else b[k]-a[k] for k in keys]
    return {"mdp_ids": keys, "differences": diffs, "direction": direction, "n_pairs": len(keys)}


def paired_bootstrap_ci(differences, *, confidence=0.95, n_resamples=10000, seed=20261205):
    """Deterministic percentile bootstrap over paired MDP-level differences."""
    xs = _finite_vector(differences, "differences", minimum=2)
    if not 0.5 < confidence < 1: raise ValueError("confidence must be in (0.5, 1)")
    if not isinstance(n_resamples, int) or n_resamples < 1000: raise ValueError("n_resamples must be an integer >= 1000")
    rng = random.Random(int(seed)); n = len(xs)
    boot = sorted(mean(xs[rng.randrange(n)] for _ in range(n)) for _ in range(n_resamples))
    alpha = (1-confidence)/2
    lo_i = max(0, min(n_resamples-1, math.floor(alpha*n_resamples)))
    hi_i = max(0, min(n_resamples-1, math.ceil((1-alpha)*n_resamples)-1))
    return {"estimate": mean(xs), "confidence": confidence, "interval": [boot[lo_i], boot[hi_i]],
            "method": "paired_mdp_percentile_bootstrap", "n_pairs": n, "n_resamples": n_resamples,
            "seed": int(seed), "warning": "Percentile bootstrap is not universally calibrated; inspect skew, tails and small-sample limitations."}


def paired_sign_flip_test(differences, *, alternative="greater", n_mc=100000, seed=20261205):
    """Paired randomization/sign-flip test under exchangeable zero-effect signs."""
    xs = _finite_vector(differences, "differences", minimum=1)
    if alternative not in {"greater", "less", "two-sided"}: raise ValueError("invalid alternative")
    observed = mean(xs)
    score = (lambda v: v) if alternative == "greater" else (lambda v: -v) if alternative == "less" else abs
    threshold = score(observed)
    if len(xs) <= 20:
        total = 1 << len(xs); extreme = 0
        for mask in range(total):
            stat = mean((x if (mask >> i) & 1 else -x) for i, x in enumerate(xs))
            if score(stat) >= threshold - 1e-15: extreme += 1
        p = extreme/total; mode = "exact_sign_flip"
    else:
        if n_mc < 10000: raise ValueError("n_mc must be >= 10000 for Monte Carlo mode")
        rng = random.Random(int(seed)); extreme = 0
        for _ in range(n_mc):
            stat = mean(x if rng.getrandbits(1) else -x for x in xs)
            if score(stat) >= threshold - 1e-15: extreme += 1
        p = (extreme+1)/(n_mc+1); mode = "monte_carlo_sign_flip_plus_one"
    return {"observed_mean_difference": observed, "p_value": p, "alternative": alternative,
            "mode": mode, "n_pairs": len(xs), "n_randomizations": (1 << len(xs)) if mode == "exact_sign_flip" else n_mc,
            "seed": int(seed) if mode != "exact_sign_flip" else None,
            "assumption": "Under the null, paired differences are sign-exchangeable; this is not automatically justified by pairing alone."}


def holm_adjust(p_values):
    """Holm step-down family-wise error adjustment; returns original order."""
    ps = _finite_vector(p_values, "p_values", minimum=1)
    if any(p < 0 or p > 1 for p in ps): raise ValueError("p-values must be in [0,1]")
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); adjusted = [0.0]*m; running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, min(1.0, (m-rank)*ps[idx])); adjusted[idx] = running
    return {"raw_p_values": ps, "holm_adjusted_p_values": adjusted, "family_size": m, "method": "Holm step-down", "controls": "family-wise error rate under arbitrary dependence"}


def paired_effect_size(differences):
    xs = _finite_vector(differences, "differences", minimum=2)
    sd = stdev(xs)
    dz = mean(xs)/sd if sd else None
    return {"mean_difference": mean(xs), "sample_sd_of_differences": sd,
            "cohens_dz": dz, "effect_size_status": "defined" if sd else "undefined_zero_variance",
            "n_pairs": len(xs), "definition": "mean paired difference / sample SD of paired differences"}


def missingness_audit(rows, *, expected_mdp_ids, algorithms):
    expected = set(map(str, expected_mdp_ids)); algs = list(map(str, algorithms)); seen = {a: {} for a in algs}
    unexpected = []; duplicates = []
    for row in rows:
        a, m = str(row["algorithm"]), str(row["mdp_id"])
        if a not in seen or m not in expected: unexpected.append({"algorithm": a, "mdp_id": m}); continue
        if m in seen[a]: duplicates.append({"algorithm": a, "mdp_id": m})
        seen[a][m] = row.get("return")
    report = {}
    for a in algs:
        missing = sorted(expected-set(seen[a])); nulls = sorted(m for m,v in seen[a].items() if v is None)
        report[a] = {"missing_mdp_ids": missing, "null_return_mdp_ids": nulls, "observed": len(seen[a])}
    clean = not unexpected and not duplicates and all(not x["missing_mdp_ids"] and not x["null_return_mdp_ids"] for x in report.values())
    return {"per_algorithm": report, "unexpected_records": unexpected, "duplicate_records": duplicates,
            "admission": "PASS" if clean else "FAIL_CLOSED", "policy": "No silent complete-case deletion or imputation; discrepancies require documented adjudication."}


def paired_normal_power_plan(*, sd_difference, detectable_difference, alpha=0.05, power=0.8, alternative="two-sided"):
    """Approximate paired sample size using normal quantiles (planning only)."""
    sd=float(sd_difference); delta=abs(float(detectable_difference))
    if not math.isfinite(sd) or sd <= 0 or not math.isfinite(delta) or delta <= 0: raise ValueError("SD and detectable difference must be finite and positive")
    if not 0 < alpha < 0.5 or not 0.5 < power < 1: raise ValueError("alpha/power out of range")
    if alternative not in {"two-sided", "greater", "less"}: raise ValueError("invalid alternative")
    nd=NormalDist(); z_alpha=nd.inv_cdf(1-alpha/2 if alternative == "two-sided" else 1-alpha); z_power=nd.inv_cdf(power)
    n=((z_alpha+z_power)*sd/delta)**2
    return {"approximate_pairs": math.ceil(n), "unrounded_pairs": n, "sd_difference": sd,
            "detectable_difference": delta, "alpha": alpha, "target_power": power,
            "alternative": alternative, "method": "normal approximation for paired mean difference",
            "limitations": ["Planning approximation, not a substitute for simulation-based power under skew/heavy tails.", "Assumes independent MDP-level pairs and a stable SD estimate.", "Does not account for multiplicity unless alpha is adjusted before planning."]}


def seed_provenance(seed, *, generator="python.random.Random", purpose="unspecified"):
    payload = {"seed": int(seed), "generator": generator, "purpose": purpose}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return {**payload, "provenance_sha256": hashlib.sha256(canonical.encode()).hexdigest(),
            "warning": "A seed alone is insufficient: record software/runtime versions and independent stream derivation too."}


def validate_preregistration(manifest):
    required = ["benchmark_id", "estimand", "inferential_unit", "primary_comparison", "primary_outcome",
                "direction", "alpha", "multiplicity_family", "missing_data_policy", "bootstrap_seed",
                "planned_sample_size", "exclusion_rules", "analysis_commit"]
    missing = [k for k in required if k not in manifest or manifest[k] in (None, "", [])]
    errors = []
    if manifest.get("inferential_unit") not in {None, "mdp"}: errors.append("primary analysis must declare MDP as inferential unit or provide a separate hierarchical-model protocol")
    if "alpha" in manifest and not (isinstance(manifest["alpha"], (int,float)) and 0 < manifest["alpha"] < 0.5): errors.append("alpha must be numeric and in (0,0.5)")
    if "planned_sample_size" in manifest and (not isinstance(manifest["planned_sample_size"], int) or manifest["planned_sample_size"] < 2): errors.append("planned_sample_size must be an integer >=2")
    if manifest.get("direction") not in {None, "a_minus_b", "b_minus_a"}: errors.append("direction must be explicit")
    return {"required_fields": required, "missing_fields": missing, "errors": errors,
            "admission": "PASS" if not missing and not errors else "BLOCKED", "manifest": manifest}


def build_guardrail_report(records, *, algorithm_a, algorithm_b, expected_mdp_ids, alpha=0.05, seed=20261205):
    rows = list(records); a=[r for r in rows if str(r["algorithm"])==str(algorithm_a)]; b=[r for r in rows if str(r["algorithm"])==str(algorithm_b)]
    hierarchy = audit_observation_hierarchy(rows, declared_unit="mdp")
    missing = missingness_audit(rows, expected_mdp_ids=expected_mdp_ids, algorithms=[algorithm_a, algorithm_b])
    if hierarchy["admission"] != "PASS" or missing["admission"] != "PASS":
        return {"schema": SCHEMA, "admission": "BLOCKED", "hierarchy": hierarchy, "missingness": missing}
    paired = paired_differences(a,b)
    boot = paired_bootstrap_ci(paired["differences"], seed=seed)
    sign = paired_sign_flip_test(paired["differences"], alternative="greater", seed=seed)
    effect = paired_effect_size(paired["differences"])
    return {"schema": SCHEMA, "admission": "ANALYSIS_READY_NOT_GATE_PASS", "hierarchy": hierarchy,
            "missingness": missing, "paired": paired, "bootstrap_ci": boot, "sign_flip_test": sign,
            "effect_size": effect, "alpha": alpha,
            "decision_rule": "Report estimate, interval, raw p-value, multiplicity-adjusted p-value where applicable, effect size and assumptions; no automatic research-gate promotion."}
