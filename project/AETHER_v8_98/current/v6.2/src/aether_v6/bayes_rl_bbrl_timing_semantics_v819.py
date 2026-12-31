"""BBRL paper computation-time characterizations (v8.19), §2.3 and §3.2."""
SCHEMA = "aether.bbrl.timing_semantics.v819"
PAPER = "https://doi.org/10.1371/journal.pone.0157088"
def build_timing_contract():
 return {"schema":SCHEMA,"source":PAPER,"source_sections":["2.3","3.2","4"],
  "per_run_time_series":"B_{-1}, B_0, ..., B_{T-1}",
  "offline_time":"B_{-1}; prior exploitation/initialization before environment interaction",
  "online_time":"decision computation after interaction begins",
  "paper_characterizations":[{"name":"offline_only","metric":"B_{-1}"},{"name":"mean_online","metric":"empirical mean of online decision times"},{"name":"combined","metric":"offline bound and online mean bound jointly"}],
  "paper_policy":"run agents to completion for their parameter settings and analyze elapsed computation time post hoc; no universal computation budget is passed to all agents",
  "measurement_caveat":"paper notes precise single-decision timing can be difficult and reports trajectory-level computation time in result files",
  "fairness_implication":"a runtime threshold applied after execution is a selection/classification rule, not a hard online stopping budget",
  "aether_extension_separation":{"phase_aware_wall_clock":"additional measurement, not identical to paper's historical metric","cpu_rss_gpu":"additional resource provenance, not claimed as BBRL paper metrics","hard_deadline_enforcement":"must be separately specified and measured"},
  "not_established":["machine equivalence across paper runs and current runtime","native timer implementation details","current CLI timing field semantics"]}
