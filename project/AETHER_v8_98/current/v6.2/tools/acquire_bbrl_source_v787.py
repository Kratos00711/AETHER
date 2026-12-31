#!/usr/bin/env python3
"""Resolve and download a commit-pinned BBRL source snapshot."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether_v6.bayes_rl_bbrl_acquire_v787 import main
if __name__ == "__main__":
    main()
