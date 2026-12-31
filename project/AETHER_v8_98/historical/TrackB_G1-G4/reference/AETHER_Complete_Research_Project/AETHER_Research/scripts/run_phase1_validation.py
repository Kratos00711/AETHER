"""Run reproducible exact-oracle checks and write a compact validation record."""
from __future__ import annotations
import json
import math
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether.envs import T1Config
from aether.oracles import T1ExactDP, solve_t1_bruteforce


def main() -> None:
    lines = ["# AETHER Phase 1 measured validation", "",
             f"- Python: `{platform.python_version()}`",
             f"- Platform: `{platform.platform()}`", "",
             "| Horizon | Top-down value | Bottom-up value | States | Top-down seconds | Bottom-up seconds | Abs. difference |",
             "|---:|---:|---:|---:|---:|---:|---:|"]
    results = []
    for horizon in (4, 6, 8):
        cfg = T1Config(horizon=horizon)
        top = T1ExactDP(cfg).solve()
        bottom = solve_t1_bruteforce(cfg)
        diff = abs(top.value - bottom.value)
        expected_states = math.comb(horizon + 9, 9)
        assert diff <= 1e-12, (horizon, top, bottom)
        assert top.reachable_states == bottom.reachable_states == expected_states
        assert top.first_action == bottom.first_action
        lines.append(f"| {horizon} | {top.value:.15g} | {bottom.value:.15g} | {top.reachable_states} | {top.elapsed_seconds:.6f} | {bottom.elapsed_seconds:.6f} | {diff:.3g} |")
        results.append({"horizon": horizon, "value": top.value,
                        "first_action": top.first_action,
                        "reachable_states": top.reachable_states,
                        "expected_states": expected_states,
                        "top_down_seconds": top.elapsed_seconds,
                        "bottom_up_seconds": bottom.elapsed_seconds,
                        "absolute_difference": diff})
    lines += ["", "## Interpretation", "",
              "Both independently structured solvers agree within 1e-12 and enumerate the full weak-composition state space for each tested horizon. The measured timings are machine-specific, not general performance guarantees.",
              "", "## Machine-readable results", "", "```json",
              json.dumps({"python": platform.python_version(), "results": results}, indent=2), "```", ""]
    out = ROOT / "docs/phase1/PHASE1_VALIDATION.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:9]))
    print(f"\nWrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
