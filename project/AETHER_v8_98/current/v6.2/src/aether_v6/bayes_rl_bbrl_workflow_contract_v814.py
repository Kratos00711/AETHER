"""Documentation-grounded BBRL three-stage experiment workflow (v8.14).

Only option names explicitly present in the archived Run-experiments wiki are
encoded. This module creates a human-reviewable plan; it never launches BBRL.
"""
from __future__ import annotations
import math
SCHEMA="aether.bbrl.documented_workflow_contract.v814"
STAGES={
 "offline_learning":{"mode":"--offline_learning","options":["--agent","--mdp_distribution","--output"],"artifact":"trained_agent"},
 "new_experiment":{"mode":"--new_experiment","options":["--name","--mdp_distribution","--n_mdps","--n_simulations_per_mdp","--discount_factor","--horizon_limit","--output"],"artifact":"experiment"},
 "run_experiment":{"mode":"--run_experiment","options":["--experiment","--agent","--n_threads","--output","--refresh_frequency","--backup_frequency"],"artifact":"results"},
}
def _positive_int(v,name):
    if isinstance(v,bool) or not isinstance(v,int) or v<=0: raise ValueError(f"{name} must be a positive integer")
def build_workflow_contract(*,prior_distribution:str,test_distribution:str,agent_specification:str,
    experiment_name:str,n_mdps:int,n_simulations_per_mdp:int,discount_factor:float,horizon_limit:int,
    n_threads:int,refresh_frequency:int,backup_frequency:int,output_prefix:str)->dict:
    for v,n in [(n_mdps,"n_mdps"),(n_simulations_per_mdp,"n_simulations_per_mdp"),(horizon_limit,"horizon_limit"),(n_threads,"n_threads"),(refresh_frequency,"refresh_frequency")]: _positive_int(v,n)
    if isinstance(backup_frequency,bool) or not isinstance(backup_frequency,int) or backup_frequency<0: raise ValueError("backup_frequency must be a nonnegative integer")
    if not isinstance(discount_factor,(int,float)) or isinstance(discount_factor,bool) or not math.isfinite(discount_factor) or not 0<=discount_factor<=1: raise ValueError("discount_factor must be finite and in [0,1]")
    for v,n in [(prior_distribution,"prior_distribution"),(test_distribution,"test_distribution"),(agent_specification,"agent_specification"),(experiment_name,"experiment_name"),(output_prefix,"output_prefix")]:
        if not isinstance(v,str) or not v.strip(): raise ValueError(f"{n} must be a non-empty string")
    return {"schema":SCHEMA,"workflow":"offline_learning -> new_experiment -> run_experiment",
      "stages":[
       {"stage":"offline_learning","mode":"--offline_learning","documented_options":{"--agent":"[agent specification; exact grammar unresolved]","--mdp_distribution":prior_distribution,"--output":output_prefix+"_agent.dat"},"requires":"prior distribution","produces":"trained-agent artifact"},
       {"stage":"new_experiment","mode":"--new_experiment","documented_options":{"--name":experiment_name,"--mdp_distribution":test_distribution,"--n_mdps":n_mdps,"--n_simulations_per_mdp":n_simulations_per_mdp,"--discount_factor":discount_factor,"--horizon_limit":horizon_limit,"--output":output_prefix+"_experiment.dat"},"requires":"test distribution","produces":"experiment artifact"},
       {"stage":"run_experiment","mode":"--run_experiment","documented_options":{"--experiment":output_prefix+"_experiment.dat","--agent":output_prefix+"_agent.dat [interpretation requires --help/source verification]","--n_threads":n_threads,"--output":output_prefix+"_results.dat","--refresh_frequency":refresh_frequency,"--backup_frequency":backup_frequency},"requires":"trained-agent and experiment artifacts","produces":"results artifact"}],
      "documented_artifact_behaviour":{"compressed_output_suffix":".zz when --compress_output is supplied","trajectory_option":"--save_trajectories","backup":"--backup_frequency controls periodic backup; documentation says a discovered backup is resumed on startup"},
      "execution_authorized":False,"argv_emitted":False,"native_execution_performed":False,
      "unresolved_items":["exact --agent argument grammar and whether run-stage --agent consumes a serialized agent file","exact option types, defaults, bounds and parser validation require BBRL-DDS --help or source","binary .dat serialization and .zz compression implementation require source inspection"],
      "source_provenance":"BBRL project wiki Run-experiments page; documentation-level contract only"}
