"""Figure-transcribed Dearden's Maze domain (Guez et al. 2013 Fig. 9b), v7.72.

The published figure is a 7x6 cell diagram. Nine blocked cells leave 33
walkable cells; augmenting each with an 8-valued three-flag bitmask gives
exactly 264 states, matching the paper's stated state count. The diagram
transcription is recorded explicitly below. Strens (2000), Section 6.1, specifies cardinal moves, wall-bump self-loops,
a 0.1 probability of slipping to a perpendicular direction, reward equal to
the number of collected flags on reaching the goal, and immediate reset to the
start. This implementation splits the 0.1 slip mass equally over the two
perpendicular directions (0.05 each); that is an explicit symmetric
operationalization of the text's singular “a direction perpendicular”.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
import random

ROWS, COLS = 6, 7
# Coordinates (row, column), transcribed from Guez et al. (2013), Fig. 9(b).
BLOCKED = frozenset({(0,1),(0,4),(1,1),(1,4),(3,0),(3,1),(3,5),(3,6),(5,6)})
START = (0,0)
GOAL = (0,6)
FLAGS = ((0,2),(4,6),(5,0))
HORIZON = 20000
GAMMA = 0.95
UP, RIGHT, DOWN, LEFT = range(4)
_DELTAS = ((-1,0),(0,1),(1,0),(0,-1))
FREE_CELLS = tuple((r,c) for r in range(ROWS) for c in range(COLS) if (r,c) not in BLOCKED)
_CELL_TO_INDEX = {cell:i for i,cell in enumerate(FREE_CELLS)}

@dataclass(frozen=True)
class MazeState:
    cell: tuple[int,int]
    flag_mask: int

class DeardensMaze:
    def __init__(self):
        self.state = MazeState(START, 0)
        self.steps = 0

    @staticmethod
    def encode(state: MazeState) -> int:
        if state.cell not in _CELL_TO_INDEX or isinstance(state.flag_mask,bool) or not isinstance(state.flag_mask,int) or not 0 <= state.flag_mask < 8:
            raise ValueError("invalid maze state")
        return _CELL_TO_INDEX[state.cell] * 8 + state.flag_mask

    @staticmethod
    def decode(index: int) -> MazeState:
        if isinstance(index,bool) or not isinstance(index,int) or not 0 <= index < 264:
            raise ValueError("state index must be in [0,263]")
        cell_i, mask = divmod(index, 8)
        return MazeState(FREE_CELLS[cell_i], mask)

    def transition_outcomes(self, state: MazeState, action: int):
        """Return (next_state, reward, probability) outcomes for a source step."""
        if isinstance(action,bool) or not isinstance(action,int) or action not in range(4):
            raise ValueError("action must be in [0,3]")
        if state.cell not in _CELL_TO_INDEX or not 0 <= state.flag_mask < 8:
            raise ValueError("invalid maze state")
        # Intended action with probability .9; the two perpendicular actions
        # share the .1 slip probability equally. Walls leave position unchanged.
        perpendicular = ((action + 1) % 4, (action + 3) % 4)
        directions = ((action, .9), (perpendicular[0], .05), (perpendicular[1], .05))
        outcomes = []
        for actual_action, probability in directions:
            dr, dc = _DELTAS[actual_action]
            candidate = (state.cell[0] + dr, state.cell[1] + dc)
            if candidate not in _CELL_TO_INDEX:
                candidate = state.cell
            if candidate == GOAL:
                outcomes.append((MazeState(START, 0), float(state.flag_mask.bit_count()), probability))
            else:
                mask = state.flag_mask
                if candidate in FLAGS:
                    mask |= 1 << FLAGS.index(candidate)
                outcomes.append((MazeState(candidate, mask), 0.0, probability))
        return tuple(outcomes)

    def step(self, action: int, rng: random.Random | None = None) -> tuple[MazeState, float, bool]:
        rng = rng or random.Random()
        outcomes = self.transition_outcomes(self.state, action)
        u = rng.random(); cumulative = 0.0
        chosen = outcomes[-1]
        for outcome in outcomes:
            cumulative += outcome[2]
            if u < cumulative:
                chosen = outcome
                break
        nxt, reward, _ = chosen
        self.state = nxt
        self.steps += 1
        return nxt, reward, self.steps >= HORIZON

    def reset(self):
        self.state, self.steps = MazeState(START,0), 0

    @staticmethod
    def metadata() -> dict:
        return {
            "source": "Guez, Silver & Dayan (2013), Figure 9(b), Section 4.1",
            "rows": ROWS, "columns": COLS, "blocked_cells": sorted(BLOCKED),
            "walkable_cells": len(FREE_CELLS), "flag_count": 3,
            "augmented_state_count": len(FREE_CELLS)*8,
            "start": START, "goal": GOAL, "flags": FLAGS,
            "horizon": HORIZON, "gamma": GAMMA,
            "action_model": "0.9 intended direction; 0.05 each perpendicular; wall bump self-loop",
            "action_model_status": "SOURCE_TEXT_PLUS_EXPLICIT_SYMMETRIC_SLIP_SPLIT",
            "reward_timing": "on entering goal, reward equals collected flag count and reset immediately to start with flags cleared",
            "reward_timing_status": "SOURCE_SPECIFIED_BY_STRENS_2000_SECTION_6_1",
        }
