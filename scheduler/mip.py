"""Mixed-integer programming model (OR-Tools linear solver, SCIP backend)."""
from ortools.linear_solver import pywraplp

from .instance import *


def solve(inst, time_limit=30.0, backend="SCIP"):
    m = pywraplp.Solver.CreateSolver(backend)
    if m is None:
        raise RuntimeError(f"backend {backend} not available")
    E, D, S = inst.employees, range(inst.days), range(len(SHIFTS))
    x = {(e, d, s): m.BoolVar(f"x_{e}_{d}_{s}") for e in E for d in D for s in S}
    under = {}
    for d in D:
        for s in S:
            under[d, s] = m.IntVar(0, inst.demand[d][s], f"under_{d}_{s}")
            m.Add(sum(x[e, d, s] for e in E) + under[d, s] == inst.demand[d][s])
            m.Add(sum(x[e, d, s] for e in inst.qualified) >= 1)
    for e in E:
        for d in D:
            m.Add(sum(x[e, d, s] for s in S) <= 1)
        for d in range(inst.days - 1):
            for a, b in FORBIDDEN:
                m.Add(x[e, d, a] + x[e, d + 1, b] <= 1)
        for w in range(0, inst.days, 7):
            m.Add(SHIFT_HOURS * sum(x[e, d, s] for d in D[w:w + 7] for s in S)
                  <= inst.max_hours[e])
        for d in range(inst.days - MAX_CONSECUTIVE):
            m.Add(sum(x[e, t, s] for t in D[d:d + MAX_CONSECUTIVE + 1] for s in S)
                  <= MAX_CONSECUTIVE)

    def spread(counts, name):
        hi = m.NumVar(0, inst.days, f"hi_{name}")
        lo = m.NumVar(0, inst.days, f"lo_{name}")
        for c in counts:
            m.Add(c <= hi)
            m.Add(c >= lo)
        return hi - lo

    nights = spread([sum(x[e, d, NIGHT] for d in D) for e in E], "night")
    weekends = spread([sum(x[e, d, s] for d in D if is_weekend(d) for s in S)
                       for e in E], "weekend")
    m.Minimize(W_UNDER * sum(under.values())
               + W_REQUEST * sum(x[e, d, s] for e, d in inst.requests for s in S)
               + W_FAIR * (nights + weekends))
    m.SetTimeLimit(int(time_limit * 1000))
    status = m.Solve()
    names = {m.OPTIMAL: "OPTIMAL", m.FEASIBLE: "FEASIBLE", m.INFEASIBLE: "INFEASIBLE"}
    result = {"status": names.get(status, "UNKNOWN"), "seconds": m.wall_time() / 1000,
              "objective": None, "bound": None, "schedule": None}
    if status in (m.OPTIMAL, m.FEASIBLE):
        result.update(objective=round(m.Objective().Value()),
                      bound=m.Objective().BestBound(),
                      schedule={k for k, v in x.items() if v.solution_value() > 0.5})
    return result
