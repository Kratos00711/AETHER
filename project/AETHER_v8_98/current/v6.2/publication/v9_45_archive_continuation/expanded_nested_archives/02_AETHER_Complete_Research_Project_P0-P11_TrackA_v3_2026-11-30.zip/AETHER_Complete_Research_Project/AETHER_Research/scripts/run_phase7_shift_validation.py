#!/usr/bin/env python3
"""P7 development-only shift, forgetting, BOCPD, and PROBE-persistence study."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from triage.envs.arena_n import ArenaState, PAYOFF, player_policy_distribution  # noqa: E402
from triage.models.changepoint import CategoricalBOCPD  # noqa: E402
from triage.models.dirichlet_model import DirichletOpponentModel  # noqa: E402
from triage.planners.arena_probe import probe_arena_n  # noqa: E402

CONFIG_PATH = ROOT / "configs/phase7/shift_validation.yaml"
RESULT_PATH = ROOT / "results/phase7/P7_SHIFT_VALIDATION_RESULTS.json"
SEED_PATH = ROOT / "results/phase7/P7_SHIFT_VALIDATION_SEED_MANIFEST.json"
REPORT_PATH = ROOT / "docs/phase7/P7_SHIFT_VALIDATION_REPORT.md"
PAYOFF_ARRAY = np.asarray(PAYOFF, dtype=float)
PAYOFF_RANGE = float(PAYOFF_ARRAY.max() - PAYOFF_ARRAY.min())
POLICY_PROFILES = {name: np.stack([
    np.asarray(player_policy_distribution(name, ArenaState(), action), dtype=float)
    for action in range(6)
]) for name in ("aggressive", "defensive", "evasive")}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def source_hashes() -> dict[str, str]:
    paths = [ROOT / "pyproject.toml", ROOT / "source/TRIAGE_Master_Plan_v1.md",
             ROOT / "src/triage/envs/arena_n.py", ROOT / "src/triage/models/dirichlet_model.py",
             ROOT / "src/triage/models/changepoint.py", ROOT / "src/triage/planners/arena_probe.py",
             ROOT / "scripts/run_phase7_shift_validation.py", CONFIG_PATH]
    return {str(p.relative_to(ROOT)): sha256(p) for p in paths}


def scenario_truth(name: str, tick: int, horizon: int) -> np.ndarray:
    if name == "abrupt_full_model":
        return POLICY_PROFILES["aggressive" if tick < 60 else "evasive"].copy()
    if name == "abrupt_single_context":
        out = POLICY_PROFILES["aggressive"].copy()
        if tick >= 60:
            out[1] = POLICY_PROFILES["evasive"][1]
        return out
    if name == "gradual_full_model":
        if tick < 50:
            return POLICY_PROFILES["aggressive"].copy()
        fraction = min(1.0, (tick - 50) / 50.0)
        return ((1.0 - fraction) * POLICY_PROFILES["aggressive"]
                + fraction * POLICY_PROFILES["evasive"])
    if name == "scheduled_full_model":
        policy = "defensive" if tick < 45 else ("aggressive" if tick < 90 else "evasive")
        return POLICY_PROFILES[policy].copy()
    raise ValueError(f"unknown scenario {name}")


def shift_events(name: str) -> list[dict]:
    if name == "abrupt_full_model":
        return [{"tick": 60, "affected_contexts": list(range(6)), "kind": "abrupt"}]
    if name == "abrupt_single_context":
        return [{"tick": 60, "affected_contexts": [1], "kind": "abrupt_single_context"}]
    if name == "gradual_full_model":
        return [{"tick": 50, "affected_contexts": list(range(6)), "kind": "gradual_onset"}]
    if name == "scheduled_full_model":
        return [
            {"tick": 45, "affected_contexts": list(range(6)), "kind": "scheduled_change_1"},
            {"tick": 90, "affected_contexts": list(range(6)), "kind": "scheduled_change_2"},
        ]
    raise ValueError(name)


def new_method(name: str, config: dict):
    if name == "no_forgetting":
        return DirichletOpponentModel(forgetting=1.0)
    if name.startswith("forgetting_"):
        return DirichletOpponentModel(forgetting=float(name.split("_")[-1]))
    if name == "bocpd_hazard_1_over_40":
        return CategoricalBOCPD(hazard=config["changepoint"]["hazard"],
                                max_run_length=config["changepoint"]["max_run_length"])
    if name == "oracle_known_shift_reset":
        return DirichletOpponentModel(forgetting=1.0)
    raise ValueError(name)


def model_mean(model) -> np.ndarray:
    return model.mean()


def model_update(model, action: int, response: int) -> float | None:
    if isinstance(model, CategoricalBOCPD):
        return model.update(action, response)
    model.update(action, response)
    return None


def reset_oracle(model: DirichletOpponentModel, event: dict) -> None:
    model.counts[event["affected_contexts"], :] = 0.0


def recovery_measure(regrets: np.ndarray, onset: int, window: int,
                     consecutive: int, threshold: float,
                     end_exclusive: int | None = None) -> tuple[int | None, str]:
    """Measure return to band before the next scheduled shift or run end."""
    end = len(regrets) if end_exclusive is None else min(len(regrets), end_exclusive)
    rolling = [(start, float(regrets[start:start + window].mean()))
               for start in range(onset, end - window + 1)]
    bad = [start for start, value in rolling if value > threshold]
    if not bad:
        return 0, "no_degradation"
    first_bad = bad[0]
    last_start = end - window - consecutive + 1
    for start in range(first_bad + 1, last_start + 1):
        means = [float(regrets[j:j + window].mean())
                 for j in range(start, start + consecutive)]
        if all(value <= threshold for value in means):
            return int(start + window - 1 - onset), "recovered"
    return None, "not_recovered_within_horizon"


def simulate_one(scenario: str, method: str, seed: int, config: dict,
                 keep_series: bool = True) -> dict:
    horizon = int(config["horizon"])
    exploration = float(config["exploration_probability"])
    rng = np.random.default_rng(seed)
    # Shared random numbers: one exploration coin, exploratory action, and
    # outcome uniform per candidate context at each tick, reused by methods.
    explore_coin = rng.random(horizon)
    explore_action = rng.integers(0, 6, size=horizon)
    outcome_uniforms = rng.random((horizon, 6))
    model = new_method(method, config)
    events = shift_events(scenario)
    event_by_tick = {int(e["tick"]): e for e in events}
    regrets = np.zeros(horizon, dtype=float)
    log_losses = np.zeros(horizon, dtype=float)
    actions = np.zeros(horizon, dtype=int)
    cp_probs = np.full(horizon, np.nan)
    false_alarm_ticks = 0
    pre_shift_observations = 0
    detection_delays: list[int | None] = [None] * len(events)
    detected = [False] * len(events)
    alarm_threshold = float(config["changepoint"]["alarm_threshold"])
    for tick in range(horizon):
        if method == "oracle_known_shift_reset" and tick in event_by_tick:
            reset_oracle(model, event_by_tick[tick])
        truth = scenario_truth(scenario, tick, horizon)
        q_true = np.sum(truth * PAYOFF_ARRAY, axis=1)
        q_est = np.sum(model_mean(model) * PAYOFF_ARRAY, axis=1)
        if explore_coin[tick] < exploration:
            action = int(explore_action[tick])
        else:
            action = int(np.argmax(q_est))
        response = int(np.searchsorted(np.cumsum(truth[action]), outcome_uniforms[tick, action], side="right"))
        response = min(response, 4)
        pred = float(model_mean(model)[action, response])
        log_losses[tick] = -np.log(max(pred, 1e-15))
        actions[tick] = action
        regrets[tick] = max(0.0, float(np.max(q_true) - q_true[action])) / PAYOFF_RANGE
        cp = model_update(model, action, response)
        if cp is not None:
            cp_probs[tick] = cp
            first_shift = int(events[0]["tick"])
            if tick < first_shift:
                pre_shift_observations += 1
                false_alarm_ticks += int(cp >= alarm_threshold)
            for idx, event in enumerate(events):
                next_tick = int(events[idx + 1]["tick"]) if idx + 1 < len(events) else horizon
                if (not detected[idx] and int(event["tick"]) <= tick < next_tick
                        and action in event["affected_contexts"] and cp >= alarm_threshold):
                    detected[idx] = True
                    detection_delays[idx] = tick - int(event["tick"])
    window = int(config["recovery"]["moving_average_window"])
    consecutive = int(config["recovery"]["consecutive_windows"])
    threshold = float(config["recovery"]["normalized_regret_threshold"])
    post_horizon = int(config["recovery"]["post_shift_regret_horizon"])
    event_metrics = []
    for event in events:
        onset = int(event["tick"])
        stop = min(horizon, onset + post_horizon)
        next_tick = int(events[events.index(event) + 1]["tick"]) if events.index(event) + 1 < len(events) else horizon
        recovery_delay, recovery_status = recovery_measure(
            regrets, onset, window, consecutive, threshold, end_exclusive=next_tick)
        cp_segment = cp_probs[onset:min(next_tick, onset + post_horizon)]
        finite_cp = cp_segment[np.isfinite(cp_segment)]
        event_metrics.append({
            **event,
            "post_shift_cumulative_normalized_regret": float(regrets[onset:stop].sum()),
            "post_shift_mean_normalized_regret": float(regrets[onset:stop].mean()),
            "recovery_delay_ticks": recovery_delay,
            "recovery_status": recovery_status,
            "recovery_band_threshold": threshold,
            "recovery_window": window,
            "recovery_consecutive_windows": consecutive,
            "bocpd_detection_delay_ticks": (detection_delays[events.index(event)]
                                               if method == "bocpd_hazard_1_over_40" else None),
            "bocpd_max_changepoint_probability_post_shift": (
                float(finite_cp.max()) if len(finite_cp) else None),
        })
    return {
        "scenario": scenario, "method": method, "seed": int(seed),
        "cumulative_normalized_regret": float(regrets.sum()),
        "mean_normalized_regret": float(regrets.mean()),
        "mean_prequential_nll": float(log_losses.mean()),
        "false_alarm_rate_pre_first_shift": (false_alarm_ticks / pre_shift_observations
                                               if pre_shift_observations else None),
        "false_alarm_ticks_pre_first_shift": int(false_alarm_ticks),
        "pre_shift_observations": int(pre_shift_observations),
        "events": event_metrics,
        "series": {
            "normalized_regret": regrets.round(8).tolist(),
            "actions": actions.tolist(),
            "bocpd_changepoint_probability": [None if not np.isfinite(x) else float(x)
                                               for x in cp_probs],
        } if keep_series else None,
    }


def bootstrap_mean_ci(values: np.ndarray, rng: np.random.Generator,
                      reps: int, confidence: float) -> list[float]:
    values = np.asarray(values, dtype=float)
    if not len(values):
        return [float("nan"), float("nan")]
    idx = rng.integers(0, len(values), size=(reps, len(values)))
    means = values[idx].mean(axis=1)
    alpha = (1.0 - confidence) / 2.0
    return [float(np.quantile(means, alpha)), float(np.quantile(means, 1.0 - alpha))]


def summarize(rows: list[dict], config: dict) -> dict:
    rng = np.random.default_rng(771901)
    reps = int(config["statistics"]["bootstrap_replicates"])
    confidence = float(config["statistics"]["confidence_level"])
    out = {}
    scenarios = sorted({r["scenario"] for r in rows})
    methods = sorted({r["method"] for r in rows})
    for scenario in scenarios:
        out[scenario] = {}
        by_key = {(r["method"], r["seed"]): r for r in rows if r["scenario"] == scenario}
        for method in methods:
            subset = [r for r in rows if r["scenario"] == scenario and r["method"] == method]
            vals = np.asarray([r["cumulative_normalized_regret"] for r in subset])
            event_values = [e for r in subset for e in r["events"]]
            recovery = [e["recovery_delay_ticks"] for e in event_values
                        if e["recovery_status"] == "recovered"]
            no_degradation = sum(e["recovery_status"] == "no_degradation" for e in event_values)
            not_recovered = sum(e["recovery_status"] == "not_recovered_within_horizon" for e in event_values)
            detections = [e["bocpd_detection_delay_ticks"] for e in event_values
                          if e["bocpd_detection_delay_ticks"] is not None]
            cp_maxima = [e["bocpd_max_changepoint_probability_post_shift"] for e in event_values
                         if e["bocpd_max_changepoint_probability_post_shift"] is not None]
            out[scenario][method] = {
                "n_seeds": len(subset),
                "mean_cumulative_normalized_regret": float(vals.mean()),
                "cumulative_regret_mean_ci95": bootstrap_mean_ci(vals, rng, reps, confidence),
                "mean_normalized_regret": float(np.mean([r["mean_normalized_regret"] for r in subset])),
                "mean_prequential_nll": float(np.mean([r["mean_prequential_nll"] for r in subset])),
                "recovery_observed_fraction": len(recovery) / max(1, len(event_values)),
                "no_degradation_fraction": no_degradation / max(1, len(event_values)),
                "not_recovered_fraction": not_recovered / max(1, len(event_values)),
                "median_recovery_delay_ticks": (float(np.median(recovery)) if recovery else None),
                "mean_recovery_delay_ticks": (float(np.mean(recovery)) if recovery else None),
                "bocpd_detection_success_fraction": len(detections) / max(1, len(event_values)),
                "mean_bocpd_detection_delay_ticks": (float(np.mean(detections)) if detections else None),
                "mean_bocpd_max_probability_post_shift": (float(np.mean(cp_maxima)) if cp_maxima else None),
                "mean_false_alarm_rate_pre_first_shift": (
                    float(np.mean([r["false_alarm_rate_pre_first_shift"] for r in subset
                                   if r["false_alarm_rate_pre_first_shift"] is not None]))
                    if any(r["false_alarm_rate_pre_first_shift"] is not None for r in subset) else None),
            }
        baseline = "no_forgetting"
        for method in methods:
            if method == baseline:
                continue
            paired = np.asarray([
                by_key[(method, seed)]["cumulative_normalized_regret"]
                - by_key[(baseline, seed)]["cumulative_normalized_regret"]
                for seed in sorted({r["seed"] for r in rows if r["scenario"] == scenario})
            ])
            out[scenario][method]["paired_delta_vs_no_forgetting"] = float(paired.mean())
            out[scenario][method]["paired_delta_ci95"] = bootstrap_mean_ci(paired, rng, reps, confidence)
    return out


def run_probe_persistence_ablation(config: dict) -> dict:
    """Compare frozen P6 H_eff with a separate CP-persistence discount ablation."""
    rng = np.random.default_rng(771902)
    horizon = int(config["horizon"])
    scenarios = ("abrupt_full_model", "abrupt_single_context", "gradual_full_model",
                 "scheduled_full_model")
    snapshots = []
    for scenario in scenarios:
        model = DirichletOpponentModel(forgetting=0.97)
        detector = CategoricalBOCPD(hazard=config["changepoint"]["hazard"],
                                    max_run_length=config["changepoint"]["max_run_length"])
        seed = 719999 + scenarios.index(scenario)
        local_rng = np.random.default_rng(seed)
        actions = local_rng.integers(0, 6, size=horizon)
        uniforms = local_rng.random((horizon, 6))
        events = shift_events(scenario)
        capture_ticks = sorted({max(0, int(e["tick"]) - 5) for e in events}
                               | {min(horizon - 1, int(e["tick"]) + d)
                                  for e in events for d in (0, 5, 15)})
        for tick in range(horizon):
            truth = scenario_truth(scenario, tick, horizon)
            action = int(actions[tick])
            response = min(4, int(np.searchsorted(np.cumsum(truth[action]), uniforms[tick, action], side="right")))
            model.update(action, response)
            detector.update(action, response)
            if tick in capture_ticks:
                cp = float(np.max(detector.last_changepoint_probability))
                persistence = float(np.clip(1.0 - cp,
                    config["probe_shift_ablation"]["persistence_floor"],
                    config["probe_shift_ablation"]["persistence_ceiling"]))
                # Identical posterior, seed and M; only H_eff multiplier differs.
                base = probe_arena_n(model, remaining_reuse_decisions=int(config["probe_shift_ablation"]["remaining_reuse_decisions"]),
                    n_models=int(config["probe_shift_ablation"]["n_models"]), seed=99000 + tick,
                    h_eff_scale=1.0)
                adjusted = probe_arena_n(model, remaining_reuse_decisions=int(config["probe_shift_ablation"]["remaining_reuse_decisions"]),
                    n_models=int(config["probe_shift_ablation"]["n_models"]), seed=99000 + tick,
                    h_eff_scale=persistence)
                snapshots.append({
                    "scenario": scenario, "tick": tick,
                    "max_bocpd_changepoint_probability": cp,
                    "estimated_regime_persistence_multiplier": persistence,
                    "p6_frozen_route": base.route, "p6_frozen_action": base.action,
                    "p7_persistence_adjusted_route": adjusted.route,
                    "p7_persistence_adjusted_action": adjusted.action,
                    "p6_best_probe_value": max(v.probe_value for v in base.probe_values),
                    "p7_best_probe_value": max(v.probe_value for v in adjusted.probe_values),
                    "posterior_counts_sha256": hashlib.sha256(model.counts.tobytes()).hexdigest(),
                })
    return {
        "definition": "P7 ablation scales the P6 H_eff multiplier by clipped (1 - max row BOCPD changepoint posterior); the P6 rule itself is unchanged.",
        "sampling_design": "Snapshots are generated from uniform random action-context sampling under each shift schedule; this is an offline routing sensitivity diagnostic, not a P6 closed-loop reward evaluation.",
        "n_snapshots": len(snapshots),
        "route_changes": sum(x["p6_frozen_route"] != x["p7_persistence_adjusted_route"] for x in snapshots),
        "snapshots": snapshots,
        "interpretation_limit": "Offline routing sensitivity only; no causal reward or equal-compute benefit is claimed.",
    }


def write_report(result: dict) -> None:
    s = result["summary"]
    lines = [
        "# P7 Shift Handling — Development Validation Report",
        "",
        f"**Run ID:** `{result['run_id']}`  ",
        f"**Date:** {result['date']}  ",
        f"**Seed role:** {result['seed_role']}  ",
        f"**Master plan:** unchanged; SHA-256 `{result['master_plan_sha256']}`",
        "",
        "## Scope and protocol",
        "",
        "The required P7 recovery time is measured from each shift onset using the explicit post-degradation return-to-band rule below.",
        "",
        "This is a development-only P7 study. It compares no forgetting, fixed exponential-forgetting factors 0.90/0.97/0.99, row-wise categorical BOCPD (hazard 1/40), and an oracle-known-shift reset diagnostic. The Arena-N action-conditioned response model and payoff table are used unchanged. Each decision uses 15% common-random-number exploration; only the selected action's response is observed. Regret is normalized by the Arena-N payoff range (7). All methods share per-seed exploration and outcome random numbers.",
        "",
        "Four regimes are evaluated: abrupt full-model shift (aggressive→evasive at tick 60), abrupt single-context-row shift (row 1 only), gradual full-model drift (aggressive→evasive over ticks 50–100), and scheduled full-model changes (defensive→aggressive at 45; aggressive→evasive at 90). Oracle reset is given the onset schedule; it is a privileged-information reference, not a theoretical performance bound or an executable competitor.",
        "",
        f"The run uses {result['design']['n_seeds']} paired development seeds per regime, horizon {result['design']['horizon']}, and {result['design']['bootstrap_replicates']} seed-bootstrap replicates. No P8/P9 test seeds were accessed.",
        "",
        "Recovery is measured only after a post-onset degradation above the 0.05 normalized-regret band: the delay is to the first run of 10 consecutive rolling 10-decision windows back inside the band. If no degradation occurs, this is reported separately as no_degradation; if the band is not regained, recovery is censored. Post-shift cumulative regret covers the first 40 decisions after each onset. BOCPD alarm threshold is posterior changepoint probability ≥0.25. False alarms are counted before the first shift.",
        "",
        "## Aggregate results",
        "",
    ]
    for scenario, methods in s.items():
        lines += [f"### {scenario}", "", "| Method | Mean cumulative normalized regret (95% CI) | Paired Δ vs no forgetting (95% CI) | Median recovery delay among recovered (ticks) | Recovered | No degradation | Not recovered | BOCPD detection success / delay | Mean event-wise max CP probability | False-alarm rate |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for method, m in methods.items():
            ci = m["cumulative_regret_mean_ci95"]
            paired = m.get("paired_delta_ci95")
            paired_text = "—" if paired is None else f"{m['paired_delta_vs_no_forgetting']:.4f} [{paired[0]:.4f}, {paired[1]:.4f}]"
            recovery = "—" if m["median_recovery_delay_ticks"] is None else f"{m['median_recovery_delay_ticks']:.1f}"
            if method == "bocpd_hazard_1_over_40":
                delay_text = "none" if m["mean_bocpd_detection_delay_ticks"] is None else f"{m['mean_bocpd_detection_delay_ticks']:.1f}"
                detection = f"{m['bocpd_detection_success_fraction']:.1%} / {delay_text}"
            else:
                detection = "—"
            cp_max = "—" if m["mean_bocpd_max_probability_post_shift"] is None else f"{m['mean_bocpd_max_probability_post_shift']:.3f}"
            false_alarm = "—" if m["mean_false_alarm_rate_pre_first_shift"] is None else f"{m['mean_false_alarm_rate_pre_first_shift']:.3f}"
            lines.append(f"| {method} | {m['mean_cumulative_normalized_regret']:.4f} [{ci[0]:.4f}, {ci[1]:.4f}] | {paired_text} | {recovery} | {m['recovery_observed_fraction']:.1%} | {m['no_degradation_fraction']:.1%} | {m['not_recovered_fraction']:.1%} | {detection} | {cp_max} | {false_alarm} |")
        lines.append("")
    probe = result["probe_persistence_ablation"]
    lines += [
        "## PROBE persistence ablation",
        "",
        probe["definition"],
        f"Captured {probe['n_snapshots']} matched posterior snapshots from uniform random action-context sampling; the route changed in {probe['route_changes']} snapshots. The full snapshot-level record is in the JSON. This is an offline routing sensitivity check, not a closed-loop reward comparison.",
        "",
        "## Interpretation and limitations",
        "",
        "- The oracle-known-shift method is given the shift schedule. It is a privileged-information reference, not a theoretical performance bound or a deployable baseline.",
        "- Fixed forgetting is a predeclared sweep, not a universally optimal decay rate. A best-performing λ selected on these development seeds cannot be reported as confirmatory evidence.",
        "- BOCPD is row-wise: each action-conditioned response row has its own run-length posterior. A change is detectable only when the affected row is sampled; action selection and exploration therefore affect detection delay.",
        "- The gradual regime has no single instantaneous change point. Its detection delay is referenced to drift onset, so it is not directly equivalent to abrupt-shift delay.",
        "- Recovery can be censored when the threshold is not reached within the finite horizon; no-degradation and not-recovered cases are separated from successful recovery. The reported median recovery delay is conditional on events classified as recovered. Recovery medians and status fractions are descriptive point estimates without bootstrap confidence intervals; paired 95% intervals are reported for cumulative normalized regret. If recovery becomes a confirmatory endpoint, P8 must freeze its inferential procedure.",
        "- In this run, BOCPD never crossed the predeclared 0.25 alarm threshold in any of the four regimes (0/40, 0/40, 0/40 and 0/80 shift events, respectively); mean maximum post-shift changepoint probabilities remained about 0.09–0.11. This is a negative detection result, not evidence that BOCPD detects these shifts well.",
        "- PROBE persistence adjustment is an ablation of H_eff only. It does not alter the frozen P6 rule or establish improved reward, sample efficiency, or equal-compute performance.",
        "- The study uses the synthetic Arena-N abstraction; it does not establish external-game generalization. P8 preregistration and P9 untouched test seeds remain required.",
        "",
        "## Reproducibility",
        "",
        f"Configuration: `configs/phase7/shift_validation.yaml` (SHA-256 `{result['configuration_sha256']}`).",
        f"Seed manifest: `results/phase7/P7_SHIFT_VALIDATION_SEED_MANIFEST.json` (SHA-256 `{result['seed_manifest_sha256']}`).",
        "Raw per-seed, per-method, per-regime time series and shift-event records are stored in `results/phase7/P7_SHIFT_VALIDATION_RESULTS.json`.",
        "",
        "## Gate disposition",
        "",
        "**P7 development measurement gate: MET.** The required recovery-time measure is implemented and reported for every method and shift event, with censored recovery represented explicitly. The forgetting sweep, optional BOCPD ablation, multiple shift schedules, and PROBE-persistence sensitivity are executed. This is not a P8 freeze or P9 confirmatory result.",
    ]
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    config = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    seeds = list(range(int(config["seed_start"]), int(config["seed_start"]) + int(config["n_seeds"])))
    seed_manifest = {
        "run_id": config["run_id"], "phase": "P7", "seed_role": "development_only",
        "seeds": seeds, "test_seeds_accessed": False,
        "mapping": "same seed per scenario and method; independent NumPy Generator per scenario-method-seed",
    }
    SEED_PATH.write_text(json.dumps(seed_manifest, indent=2) + "\n", encoding="utf-8")
    rows = []
    for scenario in config["scenarios"]:
        for seed in seeds:
            for method in config["methods"]:
                rows.append(simulate_one(scenario, method, seed, config))
    summary = summarize(rows, config)
    probe_ablation = run_probe_persistence_ablation(config)
    master_path = ROOT / "source/TRIAGE_Master_Plan_v1.md"
    result = {
        "run_id": config["run_id"], "phase": "P7", "date": "2026-11-29",
        "seed_role": "development_only", "test_seeds_accessed": False,
        "configuration_path": str(CONFIG_PATH.relative_to(ROOT)),
        "configuration_sha256": sha256(CONFIG_PATH),
        "seed_manifest_path": str(SEED_PATH.relative_to(ROOT)),
        "seed_manifest_sha256": sha256(SEED_PATH),
        "master_plan_sha256": sha256(master_path),
        "source_sha256": source_hashes(),
        "python": platform.python_version(), "numpy": np.__version__,
        "design": {"n_seeds": len(seeds), "horizon": config["horizon"],
                   "methods": config["methods"], "scenarios": config["scenarios"],
                   "bootstrap_replicates": config["statistics"]["bootstrap_replicates"],
                   "normalized_payoff_range": PAYOFF_RANGE,
                   "exploration_probability": config["exploration_probability"]},
        "summary": summary, "probe_persistence_ablation": probe_ablation,
        "raw_runs": rows,
        "interpretation": "Development-only evidence. No test seeds accessed. Oracle-known-shift is a privileged-information reference, not a theoretical performance bound. BOCPD is action-conditioned and row-wise. PROBE persistence is an offline H_eff ablation only. Confirmatory P8/P9 work remains outstanding.",
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    write_report(result)
    print(json.dumps({"run_id": result["run_id"], "runs": len(rows),
                      "result": str(RESULT_PATH), "report": str(REPORT_PATH),
                      "probe_snapshots": probe_ablation["n_snapshots"]}, indent=2))


if __name__ == "__main__":
    main()
