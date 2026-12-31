"""Greedy shared-budget allocator using absolute marginal regret reduction per cost."""
from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class MarginalTask:
    project_id:str
    component:str
    expected_reduction:float
    cost:float
    deadline:float=float('inf')
    @property
    def rate(self): return self.expected_reduction/self.cost

def allocate_shared_budget(tasks_by_project,budget:int,*,min_share:int=0,now:float=0.0):
    """Allocate indivisible next computations; lists are ordered by project-local depth.

    Each task's reduction is an absolute expected reduction in R_comp (not CRR).
    Tasks with component != 'rcomp' are rejected: this is the computation allocator;
    information acquisition is chosen by the separate meta-action router.
    """
    if budget<0 or min_share<0: raise ValueError('budget and min_share must be nonnegative')
    for pid,seq in tasks_by_project.items():
        if any(t.project_id!=pid or t.component!='rcomp' or t.cost<=0 for t in seq):
            raise ValueError('tasks must be positive-cost R_comp tasks assigned to their project')
    cursors={pid:0 for pid in tasks_by_project}; allocation={pid:0 for pid in tasks_by_project}; chosen=[]; spent=0.0
    def take(pid):
        nonlocal spent
        t=tasks_by_project[pid][cursors[pid]]; cursors[pid]+=1; allocation[pid]+=1; chosen.append(t); spent+=t.cost
    # Minimum-share floor first, then global marginal reduction-per-cost greedy.
    for _ in range(min_share):
        for pid in tasks_by_project:
            if cursors[pid]<len(tasks_by_project[pid]):
                t=tasks_by_project[pid][cursors[pid]]
                if spent+t.cost<=budget+1e-12: take(pid)
    while True:
        candidates=[]
        for pid,seq in tasks_by_project.items():
            j=cursors[pid]
            if j<len(seq) and seq[j].deadline>=now and spent+seq[j].cost<=budget+1e-12:
                candidates.append(seq[j])
        if not candidates: break
        best=max(candidates,key=lambda t:(t.rate,t.project_id))
        take(best.project_id)
    return {'allocation':allocation,'chosen':chosen,'spent_budget':spent,'unused_budget':budget-spent,
            'jain_fairness':(sum(allocation.values())**2/(len(allocation)*sum(v*v for v in allocation.values()))) if allocation and sum(v*v for v in allocation.values()) else 1.0}
