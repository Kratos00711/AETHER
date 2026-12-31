# S4: dynamic VOC and BMPS comparators: scoping note (not implemented for Track B v4)

**Decision:** no proxy is used under the names "dynamic VOC" or "BMPS" for the Track B v4 parity-chain testbed. The paper must keep the statement that superiority over canonical dynamic VOC, BMPS, IDS and BAMCP is not established.

**What already exists in `src/aether_v6` (read only by docstring; fidelity was not re-validated in v9.14):**
- `voc.py`: Static/Dynamic VOC-greedy for Gaussian bandit-tree metareasoning, implementing the core Sezener & Dayan (2020) definitions for a deterministic root-to-leaf tree with independent Gaussian leaf values; `voc_reference.py` is an independent quadrature reference for that special case.
- `bmps_paper_reference_v755.py`: an independent exact Bellman oracle for the Bernoulli metalevel model of Callaway et al. (UAI 2018) Sec. 4.2. Its own docstring states it is an exact small-instance reference, *not* an implementation of BMPS's learned feature-linear policy search.
- Other `bmps_*` modules (for example `bmps.py`, `bmps_dqn_v663.py`) exist; their fidelity to the published method was not assessed here.

**Why it was not done:** the existing dynamic-VOC code targets Gaussian trees, not the binary parity chain; the BMPS module is an oracle, not the published policy-search method. Mapping the parity chain onto either framework is a new modelling step whose fidelity could not be validated against published behaviour in this session.

**Recommended path:** (1) validate each implementation by reproducing a published number or figure from its source paper; (2) compare AETHER's decomposition-guided stopping against them on the settings those papers use (Gaussian trees for dynamic VOC, the Bernoulli metalevel MDP for BMPS), where the repository already has references; (3) only then discuss any comparison in the paper.
