#!/usr/bin/env python3
"""Ingest a locally supplied, commit-pinned BBRL ZIP/TAR archive."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether_v6.bayes_rl_bbrl_source_ingest_v786 import ingest_bbrl_archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="local upstream source ZIP/TAR archive")
    parser.add_argument("destination", help="empty destination directory")
    parser.add_argument("--commit-sha", required=True, help="immutable 40-character upstream commit SHA")
    args = parser.parse_args()
    result = ingest_bbrl_archive(args.archive, args.destination, commit_sha=args.commit_sha)
    print(json.dumps({k: result[k] for k in ("commit_sha", "archive_sha256", "member_count", "cpp_source_count", "symbol_hits", "all_three_agent_symbols_found")}, indent=2))


if __name__ == "__main__":
    main()
