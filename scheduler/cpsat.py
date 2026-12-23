"""Constraint programming model (OR-Tools CP-SAT)."""
from ortools.sat.python import cp_model

from .instance import *


def solve(inst, time_limit=30.0):
    m = cp_model.CpModel()
    E, D, S = inst.employees, range(inst.days), range(len(SHIFTS))
    x = {(e, d, s): m.new_bool_var(f"x_{e}_{d}_{s}") for e in E for d in D for s in S}
    under = {}
    for d in D:
        for s in S:
            under[d, s] = m.new_int_var(0, inst.demand[d][s], f"under_{d}_{s}")
            m.add(sum(x[e, d, s] for e in E) + under[d, s] == inst.demand[d][s])
            # hard rule: every shift needs a qualified lead
            m.add_bool_or([x[e, d, s] for e in inst.qualified])
    for e in E:
        for d in D:
            m.add_at_most_one(x[e, d, s] for s in S)
        for d in range(inst.days - 1):
            for a, b in FORBIDDEN:
                m.add_bool_or([x[e, d, a].Not(), x[e, d + 1, b].Not()])
        for w in range(0, inst.days, 7):
            m.add(SHIFT_HOURS * sum(x[e, d, s] for d in D[w:w + 7] for s in S)
                  <= inst.max_hours[e])
        for d in range(inst.days - MAX_CONSECUTIVE):
            m.add(sum(x[e, t, s] for t in D[d:d + MAX_CONSECUTIVE + 1] for s in S)
                  <= MAX_CONSECUTIVE)

    def spread(counts, name):
        hi = m.new_int_var(0, inst.days, f"hi_{name}")
        lo = m.new_int_var(0, inst.days, f"lo_{name}")
        for c in counts:
            m.add(c <= hi)
            m.add(c >= lo)
        return hi - lo

    nights = spread([sum(x[e, d, NIGHT] for d in D) for e in E], "night")
    weekends = spread([sum(x[e, d, s] for d in D if is_weekend(d) for s in S)
                       for e in E], "weekend")
    m.minimize(W_UNDER * sum(under.values())
               + W_REQUEST * sum(x[e, d, s] for e, d in inst.requests for s in S)
               + W_FAIR * (nights + weekends))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = 8
    status = solver.solve(m)
    result = {"status": solver.status_name(status), "seconds": solver.wall_time,
              "objective": None, "bound": None, "schedule": None}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result.update(objective=round(solver.objective_value),
                      bound=solver.best_objective_bound,
                      schedule={k for k, v in x.items() if solver.value(v)})
    return result
