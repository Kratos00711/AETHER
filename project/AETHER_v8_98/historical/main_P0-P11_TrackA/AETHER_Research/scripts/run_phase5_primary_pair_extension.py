"""Run additional development seeds for the P5 primary global-vs-equal contrast.

This script reuses the exact P5 runner and allocator implementation. It narrows
only the set of methods to the pre-specified primary comparison so that a
precision-driven seed extension does not waste compute re-running secondary
baselines. The selected methods and source hashes are stored in each chunk.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import triage.experiments.run_phase5_allocator_validation as p5


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--N", type=int, required=True)
    parser.add_argument("--seed-offset", type=int, required=True)
    parser.add_argument("--n-seeds", type=int, default=5)
    args = parser.parse_args()
    old_methods, old_baselines = p5.METHODS, p5.ALLOCATION_BASELINES
    try:
        p5.METHODS = ("global_think_heap", "equal_split")
        p5.ALLOCATION_BASELINES = ("equal_split",)
        result = p5.run(
            "configs/phase5/global_allocator.yaml",
            n_seeds=args.n_seeds, ticks=30, include_decision_log=False,
            seed_offset=args.seed_offset, agent_counts=[args.N],
        )
    finally:
        p5.METHODS, p5.ALLOCATION_BASELINES = old_methods, old_baselines
    result["methods"] = ["global_think_heap", "equal_split"]
    result["extension_note"] = "Precision-driven development-only extension of the primary global-vs-equal-split comparison; secondary baselines were not rerun for these added seeds."
    out = Path("results/phase5/dev_chunks")
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"N{args.N}_s{args.seed_offset}_{args.seed_offset+args.n_seeds}_primary_pair.json"
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"path": str(path), "N": args.N, "seed_offset": args.seed_offset,
                      "n_seeds": args.n_seeds, "records": len(result["records"]),
                      "methods": result["methods"]}, indent=2))

if __name__ == "__main__":
    main()
