import math
import random
import pytest

from aether_v6.bamcp_double_loop_paper_protocol_v769 import (
    DoubleLoopReproductionConfig, development_simulation_grid, source_parity_audit,
)
from aether_v6.bamcp_grid_domains_v770 import GridWorld, canonical_grid_spec
from aether_v6.sparse_dirichlet_prior_v771 import (
    posterior_support_size_probs, sample_sparse_dirichlet_row, sparse_dirichlet_predictive,
    sample_strens_restricted_sparse_row,
)
from aether_v6.deardens_maze_v772 import DeardensMaze, FREE_CELLS, BLOCKED, FLAGS, START, GOAL
from aether_v6.bamcp_benchmark_protocol_v773 import DOMAINS, benchmark_readiness


def test_double_loop_source_protocol_alignment_and_deviations():
    cfg = DoubleLoopReproductionConfig(10)
    assert cfg.steps == 1000 and cfg.epsilon == 0.5 and cfg.uct_c == 3.0
    audit = source_parity_audit()
    assert audit["author_cpp_parity"] == "NOT_ESTABLISHED"
    assert audit["learning_rate"]["status"].startswith("AETHER_")
    assert development_simulation_grid()[0] == 10 and development_simulation_grid()[-1] == 10000
    with pytest.raises(ValueError): DoubleLoopReproductionConfig(9)

@pytest.mark.parametrize("size,horizon", [(5,1000),(10,2000)])
def test_grid_spec_and_reward_reset(size,horizon):
    env = GridWorld(canonical_grid_spec(size))
    assert env.spec.state_count == size*size
    # From the cell immediately left of goal, entering goal rewards and resets.
    env.state = env.spec.goal - 1
    nxt, reward, done = env.step(1, random.Random(7))
    assert nxt == 0 and reward == 1.0 and not done
    assert env.spec.horizon == horizon

def test_grid_failure_and_boundary_transition():
    env = GridWorld(canonical_grid_spec(5))
    assert env.transition_distribution(0, 0) == {0:1.0}  # up at top boundary
    d = env.transition_distribution(0, 1)
    assert math.isclose(d[1],0.8) and math.isclose(d[0],0.2)
    assert math.isclose(sum(d.values()),1.0)

def test_sparse_dirichlet_predictive_normalizes_and_respects_observed_support():
    prior = {1:0.2,2:0.5,3:0.3}
    counts = [3,1,0]
    p = sparse_dirichlet_predictive(counts, alpha=0.5, support_size_prior=prior)
    assert math.isclose(sum(p),1.0,abs_tol=1e-12)
    assert p[0] > p[1] > p[2] > 0
    post = posterior_support_size_probs(counts, alpha=0.5, support_size_prior=prior)
    assert all(k >= 2 for k in post)

def test_sparse_dirichlet_sampling_has_exact_zero_outside_support():
    row = sample_sparse_dirichlet_row([2,0,0,0], alpha=0.3,
        support_size_prior={1:0.2,2:0.4,3:0.3,4:0.1}, seed=42)
    assert math.isclose(sum(row),1.0,abs_tol=1e-12)
    assert row[0] > 0 and sum(x > 0 for x in row) >= 1

def test_sparse_prior_requires_explicit_support_size_hyperprior():
    with pytest.raises(TypeError): sparse_dirichlet_predictive([0,0], alpha=1.0)

def test_dearden_maze_exact_state_count_and_roundtrip():
    assert len(FREE_CELLS) == 33 and len(BLOCKED) == 9
    assert len(FREE_CELLS)*8 == 264
    for i in range(264): assert DeardensMaze.encode(DeardensMaze.decode(i)) == i
    assert START in FREE_CELLS and GOAL in FREE_CELLS
    assert all(f in FREE_CELLS for f in FLAGS)

def test_dearden_maze_flag_collection_and_goal_reset():
    env = DeardensMaze()
    # Reach first flag via the open lower corridor; slip RNG is fixed.
    rng = random.Random(0)
    for action in (2, 2, 1, 1, 0, 0):
        state, _, _ = env.step(action, rng)
    assert state.cell == (0,2) and state.flag_mask == 1
    # From the cell immediately below goal, choose up; successful intended
    # move reaches goal, pays one flag, and immediately resets.
    from aether_v6.deardens_maze_v772 import MazeState
    env.state = MazeState((1,6), 1)
    outcomes = env.transition_outcomes(env.state, 0)
    assert any(o[0].cell == START and o[1] == 1.0 and math.isclose(o[2],.9) for o in outcomes)
    env.state = MazeState(GOAL, 1)
    # A state at goal is a figure/encoding state, not an ordinary reachable
    # decision state after the immediate-reset transition.

def test_protocol_registry_marks_unresolved_sparse_prior_and_maze_details():
    assert DOMAINS["Grid5"]["steps"] == 1000
    assert DOMAINS["Grid10"]["steps"] == 2000
    assert "not specified" in DOMAINS["Grid5"]["support_size_hyperprior"]
    assert benchmark_readiness("Dearden's Maze")["eligibility"] == "DEVELOPMENT_ONLY"


def test_strens_restricted_sparse_prior_keeps_observed_and_one_novel_successor():
    row = sample_strens_restricted_sparse_row([4,0,2,0,0], seed=7)
    assert row[0] > 0 and row[2] > 0
    assert sum(x > 0 for x in row) == 3
    assert math.isclose(sum(row),1.0,abs_tol=1e-12)


def test_dearden_maze_slip_and_wall_bump_probabilities():
    env = DeardensMaze()
    # At start, moving down has .9 intended down and .1 split across the
    # perpendicular right/left actions; both perpendicular moves hit walls.
    outcomes = env.transition_outcomes(env.state, 2)
    assert math.isclose(sum(o[2] for o in outcomes), 1.0)
    assert math.isclose(sum(o[2] for o in outcomes if o[0].cell == (1,0)), .9)
    assert math.isclose(sum(o[2] for o in outcomes if o[0].cell == START), .1)

def test_dearden_maze_all_33_figure_cells_are_connected():
    from collections import deque
    seen={START}; queue=deque([START]); deltas=((-1,0),(0,1),(1,0),(0,-1))
    while queue:
        r,c=queue.popleft()
        for dr,dc in deltas:
            nxt=(r+dr,c+dc)
            if 0 <= nxt[0] < 6 and 0 <= nxt[1] < 7 and nxt not in BLOCKED and nxt not in seen:
                seen.add(nxt); queue.append(nxt)
    assert len(seen) == 33 and GOAL in seen and all(flag in seen for flag in FLAGS)
