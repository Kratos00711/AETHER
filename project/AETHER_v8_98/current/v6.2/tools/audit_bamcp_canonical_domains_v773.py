#!/usr/bin/env python3
"""Emit source-bounded canonical BAMCP domain audit (v7.73)."""
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether_v6.bamcp_double_loop_paper_protocol_v769 import source_parity_audit
from aether_v6.bamcp_benchmark_protocol_v773 import DOMAINS, benchmark_readiness
from aether_v6.deardens_maze_v772 import DeardensMaze
out = {
  "schema": "aether.bamcp-canonical-domain-audit.v1",
  "source": "Guez, Silver & Dayan (2013), JAIR 48, Section 4.1, Appendix B, Figure 9",
  "double_loop": source_parity_audit(),
  "domains": {name: benchmark_readiness(name) for name in DOMAINS},
  "deardens_maze_figure_transcription": DeardensMaze.metadata(),
  "confirmatory_execution": False,
  "external_review": "NOT_OBTAINED",
}
p = ROOT / "diagnostics" / "BAMCP_CANONICAL_DOMAIN_AUDIT_v773.json"
p.parent.mkdir(exist_ok=True)
p.write_text(json.dumps(out, indent=2, sort_keys=True)+"\n", encoding="utf-8")
print(p)
