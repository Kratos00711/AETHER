"""Paper Appendix B benchmark distributions (v8.21).

These are FDM/Dirichlet transition-weight tensors, not sampled transition
matrices. State/action ordering follows the paper's numbered states/actions.
"""
from __future__ import annotations
import numpy as np
SCHEMA = "aether.bbrl.appendix_b.v821"
PAPER = "https://doi.org/10.1371/journal.pone.0157088"

def _repeat(rows, actions):
    return np.repeat(np.asarray(rows, dtype=float)[:, None, :], actions, axis=1)

GC_THETA = _repeat([
 [1,1,0,0,0], [1,0,1,0,0], [1,0,0,1,0],
 [1,0,0,0,1], [1,1,0,0,1]], 3)
GDL_THETA = _repeat([
 [0,1,0,0,0,1,0,0,0], [0,0,1,0,0,0,0,0,0],
 [0,0,0,1,0,0,0,0,0], [0,0,0,0,1,0,0,0,0],
 [1,0,0,0,0,0,0,0,0], [1,0,0,0,0,0,1,0,0],
 [1,0,0,0,0,0,0,1,0], [1,0,0,0,0,0,0,0,1],
 [1,0,0,0,0,0,0,0,0]], 2)

def build_grid_theta():
    """Return (25,4,25) weights, actions ordered up/down/left/right."""
    out=np.zeros((25,4,25),dtype=float)
    for i in range(1,6):
      for j in range(1,6):
        s=5*(i-1)+(j-1)
        for a,(di,dj) in enumerate(((-1,0),(1,0),(0,-1),(0,1))):
          # failure/self-loop weight is one for every state/action
          out[s,a,s]=1.0
          ni,nj=i+di,j+dj
          if 1<=ni<=5 and 1<=nj<=5 and not ((i,j,a)==(4,5,1) or (i,j,a)==(5,4,3)):
            out[s,a,5*(ni-1)+(nj-1)]=1.0
    # Terminal-adjacent moves reset to (1,1), with reward 10.
    out[5*(4-1)+(5-1),1,0]=1
    out[5*(5-1)+(4-1),3,0]=1
    return out
GRID_THETA=build_grid_theta()

def build_benchmark_contract():
    return {"schema":SCHEMA,"source":PAPER,"source_location":"Appendix B of author manuscript, pp. 32-34; paper §5.2",
      "parameter_semantics":"FDM/Dirichlet concentration weights; not normalized transition probabilities",
      "state_action_successor_tensor_order":"[state, action, successor]","action_order":{"GC":[1,2,3],"GDL":[1,2],"Grid":["up","down","left","right"]},
      "GC":{"states":5,"actions":3,"initial_state":1,"theta_shape":list(GC_THETA.shape),"theta":GC_THETA.tolist(),"reward_rule":"rho(x,u,1)=2; rho(x,u,5)=10; otherwise 0"},
      "GDL":{"states":9,"actions":2,"initial_state":1,"theta_shape":list(GDL_THETA.shape),"theta":GDL_THETA.tolist(),"reward_rule":"rho(5,u,1)=1; rho(9,u,1)=2; otherwise 0"},
      "Grid":{"states":25,"actions":4,"initial_state":1,"coordinate_to_state":"n(i,j)=5(i-1)+j; paper uses one-based labels","theta_shape":list(GRID_THETA.shape),"theta":GRID_THETA.tolist(),"reward_rule":"reward 10 on (4,5),down->(1,1) and (5,4),right->(1,1); otherwise 0","terminal_state_25_unreachable":True},
      "known_cross_document_discrepancy":{"prior_fixture_v815":"FAQ transcription row 5 [1,0,0,0,1]","paper_appendix_b":"GC state-5 row [1,1,0,0,1]","resolution":"preserve both as distinct source-specific fixtures; do not overwrite FAQ transcription"},
      "limitations":["S2 PDF itself was not downloaded in this runtime; Appendix B of the author manuscript supplies the formal definitions used here","Grid transition weights encode self-loop plus valid neighbor weights; terminal reset rows are explicit as described in Appendix B","No native BBRL parser serialization or author C++ parity is asserted"]}
