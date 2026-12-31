"""Specification fixture for BBRL v1.4's documented SBOSS --delta parser fix.

This deliberately is NOT the upstream C++ parser. It is a regression oracle
that keeps --delta and --C independent until the native parser is acquired.
"""
from __future__ import annotations
import argparse


def parse_sboss_options(argv):
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--delta", type=float, required=True)
    parser.add_argument("--C", dest="sample_count", type=int, required=True)
    parsed = parser.parse_args(list(argv))
    if parsed.delta < 0:
        parser.error("--delta must be nonnegative")
    if parsed.sample_count < 1:
        parser.error("--C must be positive")
    return {"delta": parsed.delta, "C": parsed.sample_count}
