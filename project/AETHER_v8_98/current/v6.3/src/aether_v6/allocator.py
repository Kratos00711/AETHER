"""Greedy shared-budget allocator using absolute marginal regret reduction per cost."""
from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class MarginalTask:
    project_id: str
    component: str
    expected_reduction: float
    cost: float
    deadline: float = float('inf')

    @property
    def rate(self):
        return self.expected_reduction / self.cost


def allocate_shared_budget(tasks_by_project, budget: float, *, min_share: int = 0, now: float = 0.0):
    """Allocate indivisible next computations in project-local order.

    Each task's reduction is an absolute expected reduction in R_comp (not
    CRR). Minimum-share tasks are assigned first when they are still before
    deadline and fit the budget. Remaining discretionary allocations require
    strictly positive estimated marginal benefit.
    """
    if not math.isfinite(budget) or budget < 0 or not isinstance(min_share, int) or min_share < 0:
        raise ValueError('budget must be finite/nonnegative and min_share a nonnegative integer')
    if not math.isfinite(now):
        raise ValueError('now must be finite')

    for project_id, sequence in tasks_by_project.items():
        if not project_id:
            raise ValueError('project IDs must be non-empty')
        for task in sequence:
            if (task.project_id != project_id or task.component != 'rcomp'
                    or not math.isfinite(task.expected_reduction)
                    or not math.isfinite(task.cost) or task.cost <= 0
                    or math.isnan(task.deadline)):
                raise ValueError('tasks must be finite positive-cost R_comp tasks assigned to their project')

    cursors = {pid: 0 for pid in tasks_by_project}
    allocation = {pid: 0 for pid in tasks_by_project}
    chosen = []
    spent = 0.0

    def take(pid):
        nonlocal spent
        task = tasks_by_project[pid][cursors[pid]]
        cursors[pid] += 1
        allocation[pid] += 1
        chosen.append(task)
        spent += task.cost

    # Enforce the declared floor without allocating expired tasks.
    for _ in range(min_share):
        for pid in sorted(tasks_by_project):
            j = cursors[pid]
            sequence = tasks_by_project[pid]
            if j >= len(sequence):
                continue
            task = sequence[j]
            if task.deadline >= now and spent + task.cost <= budget + 1e-12:
                take(pid)

    while True:
        candidates = []
        for pid, sequence in tasks_by_project.items():
            j = cursors[pid]
            if j >= len(sequence):
                continue
            task = sequence[j]
            if (task.deadline >= now and task.expected_reduction > 0
                    and spent + task.cost <= budget + 1e-12):
                candidates.append(task)
        if not candidates:
            break
        best = min(candidates, key=lambda task: (-task.rate, task.project_id))
        take(best.project_id)

    total_allocated = sum(allocation.values())
    squared = sum(value * value for value in allocation.values())
    fairness = (
        (total_allocated ** 2 / (len(allocation) * squared))
        if allocation and squared else 1.0
    )
    return {
        'allocation': allocation,
        'chosen': chosen,
        'spent_budget': spent,
        'unused_budget': budget - spent,
        'jain_fairness': fairness,
    }
