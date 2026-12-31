"""Source-grounded BAMCP standard-domain protocol registry, v7.73."""
from __future__ import annotations

PAPER = "Guez, Silver & Dayan (2013), JAIR 48, 841-883"
DOMAINS = {
    "Double-loop": {"states":9,"actions":2,"steps":1000,"gamma":0.95,"planning_time_cap_s_per_step":0.25,"prior_family":"symmetric Dirichlet-Multinomial","prior_alpha":"1/|S|","bamcp_simulations":[10,100,1000,10000]},
    "Grid5": {"rows":5,"columns":5,"states":25,"actions":4,"steps":1000,"gamma":0.95,"p_failure":0.2,"planning_time_cap_s_per_step":1.0,"prior_family":"Sparse Dirichlet-Multinomial","support_size_hyperprior":"not specified in main paper; author code/config required"},
    "Grid10": {"rows":10,"columns":10,"states":100,"actions":4,"steps":2000,"gamma":0.95,"p_failure":0.2,"planning_time_cap_s_per_step":1.0,"prior_family":"Sparse Dirichlet-Multinomial","support_size_hyperprior":"not specified in main paper; author code/config required"},
    "Dearden's Maze": {"states":264,"flags":3,"steps":20000,"gamma":0.95,"slip_probability":0.1,"slip_direction":"one of two perpendicular directions; symmetric 0.05/0.05 split is AETHER operationalization","goal_reward":"number of flags collected; immediate reset to start","planning_time_cap_s_per_step":1.5,"prior_family":"Sparse Dirichlet-Multinomial","support_size_hyperprior":"not specified in Guez main paper; author code/config required"},
}
PAPER_TABLE_1 = {
    "BAMCP": {"Double-loop":(387.6,1.5),"Grid5":(72.9,3.0),"Grid10":(32.7,3.0),"Dearden's Maze":(965.2,73.0)},
    "BFS3": {"Double-loop":(382.2,1.5),"Grid5":(66.0,5.0),"Grid10":(10.4,2.0),"Dearden's Maze":(240.9,46.0)},
    "SBOSS": {"Double-loop":(371.5,3.0),"Grid5":(59.3,4.0),"Grid10":(21.8,2.0),"Dearden's Maze":(671.3,126.0)},
    "BEB": {"Double-loop":(386.0,0.0),"Grid5":(67.5,3.0),"Grid10":(10.0,1.0),"Dearden's Maze":(184.6,35.0)},
}

def benchmark_readiness(domain: str) -> dict:
    if domain not in DOMAINS: raise ValueError(f"unknown benchmark domain: {domain}")
    d = DOMAINS[domain]
    blockers = []
    if d["prior_family"] == "Sparse Dirichlet-Multinomial": blockers.append("exact support-size hyperprior and author implementation settings not recovered")
    if domain == "Dearden's Maze": blockers.append("perpendicular slip split is symmetric operationalization; exact author sparse-prior configuration and C++ parity remain unverified")
    if domain == "Double-loop": blockers.append("author C++ parity and full planning-time sweep not yet independently reproduced")
    return {"domain":domain,"source_protocol":d,"paper_reference_result":PAPER_TABLE_1["BAMCP"][domain],"eligibility":"DEVELOPMENT_ONLY" if blockers else "PROTOCOL_SPECIFIED_NOT_YET_REPRODUCED","blockers":blockers}
