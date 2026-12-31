"""P9 E3 confirmatory shared-budget allocation study."""
from __future__ import annotations
import hashlib, json, os, platform, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
from triage.experiments.run_phase5_allocator_validation import run as run_equal_budget
from triage.experiments.run_phase5_equal_wallclock import run as run_equal_wallclock


def _slope_bootstrap(by_n: dict[int, np.ndarray], seed: int, reps: int = 20_000) -> dict:
    ns = sorted(by_n)
    x = np.log2(np.asarray(ns, dtype=float))
    rng = np.random.default_rng(seed)
    slopes = np.empty(reps, dtype=float)
    means = np.asarray([by_n[n].mean() for n in ns])
    point = float(np.polyfit(x, means, 1)[0])
    for i in range(reps):
        ys = []
        for n in ns:
            arr = by_n[n]
            ys.append(float(rng.choice(arr, size=len(arr), replace=True).mean()))
        slopes[i] = np.polyfit(x, ys, 1)[0]
    return {"slope_per_log2_N": point,
            "bootstrap_95_ci": [float(v) for v in np.quantile(slopes, [0.025,0.975])],
            "bootstrap_replicates": reps,
            "negative_slope_means_global_advantage_gap_grows_with_N": bool(np.quantile(slopes,0.95)<0)}


def run(config_dir: str = "configs/phase9/e3_allocator", trend_bootstrap_seed: int | None = None) -> dict:
    config_dir_path = ROOT/config_dir
    files = sorted(config_dir_path.glob("equal_budget_N*.yaml"))
    if len(files) != 4:
        raise ValueError("E3 requires one frozen equal-budget config for each N=4,16,64,256")
    results = {}
    all_records = []
    roles = set()
    for path in files:
        result = run_equal_budget(str(path.relative_to(ROOT)), include_decision_log=False)
        n = int(result["config"]["agent_counts"][0])
        roles.add(result["seed_role"])
        results[str(n)] = {k:v for k,v in result.items() if k not in ("records","agent_diagnostics","decision_log")}
        all_records.extend(result["records"])
    ns = sorted(int(n) for n in results)
    by_n = {}
    for n in ns:
        rec = [r for r in all_records if r["N"] == n]
        by_seed = {}
        for row in rec:
            by_seed.setdefault(row["seed"], {})[row["method"]] = row
        diffs = [(m["global_think_heap"]["mean_decision_regret"]-
                  m["equal_split"]["mean_decision_regret"])/7.0
                 for m in by_seed.values() if "global_think_heap" in m and "equal_split" in m]
        by_n[n] = np.asarray(diffs, dtype=float)
    if trend_bootstrap_seed is None:
        trend_bootstrap_seed = int(json.loads((ROOT/"prereg/seed_manifest_test.json").read_text())["experiments"]["E3"]["trend_bootstrap_seed"])
    trend = _slope_bootstrap(by_n, int(trend_bootstrap_seed))
    wall_path = config_dir_path/"equal_wallclock.yaml"
    wall = run_equal_wallclock(str(wall_path.relative_to(ROOT)))
    roles.add(wall["seed_role"])
    if len(roles) != 1:
        raise RuntimeError("E3 configs mix seed roles")
    seed_role = roles.pop()
    seed_manifest_path=ROOT/"prereg/seed_manifest_test.json"
    master_sha=(json.loads(seed_manifest_path.read_text())["master_plan_sha256"] if seed_manifest_path.exists()
                else hashlib.sha256((ROOT/"source/TRIAGE_Master_Plan_v1.md").read_bytes()).hexdigest())
    result = {
        "run_id": "AETHER-P9-E3-ALLOCATOR-2026-11-29-001", "phase": "P9-E3",
        "seed_role": seed_role, "commit_hash": os.environ.get("AETHER_GIT_COMMIT"),
        "master_plan_sha256": master_sha,
        "equal_simulation_budget": {"per_N": results, "records": all_records,
            "h3_gap_growth": trend,
            "normalization": "per-decision regret divided by Arena-N payoff range 7"},
        "equal_wallclock": wall,
        "interpretation": "Equal-simulation and equal-wall-clock analyses are separate. Equal-wall-clock timing covers allocator calls only; it excludes environment stepping and logging. N-specific equal-budget runs use disjoint seed roots.",
    }
    result["config_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files+[wall_path]}
    result["source_sha256"] = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in [
        "src/triage/experiments/run_phase5_allocator_validation.py",
        "src/triage/experiments/run_phase5_equal_wallclock.py",
        "src/triage/planners/allocator.py", "src/triage/planners/triage_policy.py",
        "src/triage/envs/arena_n.py"]}
    result["python"] = platform.python_version()
    return result


def main() -> None:
    result = run()
    out = ROOT/"results/phase9/E3_ALLOCATOR_CONFIRMATORY_RESULTS.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k not in ("equal_simulation_budget","equal_wallclock")}, indent=2))

if __name__ == "__main__":
    main()
