"""Solver-independent validation: plain Python, no OR-Tools."""
from .instance import *


def violations(inst, schedule):
    errors = []
    plan = {}
    for e, d, s in sorted(schedule):
        if (e, d) in plan:
            errors.append(f"two shifts: employee {e}, day {d}")
        plan[e, d] = s
    for d in range(inst.days):
        for s in range(len(SHIFTS)):
            staff = [e for e in inst.employees if (e, d, s) in schedule]
            if len(staff) > inst.demand[d][s]:
                errors.append(f"overstaffed: day {d}, shift {s}")
            if not inst.qualified.intersection(staff):
                errors.append(f"no qualified lead: day {d}, shift {s}")
    for e in inst.employees:
        worked = [d for d in range(inst.days) if (e, d) in plan]
        for d in worked:
            if (plan[e, d], plan.get((e, d + 1))) in FORBIDDEN:
                errors.append(f"rest < 11 h: employee {e}, day {d}")
        for w in range(0, inst.days, 7):
            if SHIFT_HOURS * sum(w <= d < w + 7 for d in worked) > inst.max_hours[e]:
                errors.append(f"weekly hours: employee {e}, week {w // 7}")
        run = 0
        for d in range(inst.days):
            run = run + 1 if (e, d) in plan else 0
            if run > MAX_CONSECUTIVE:
                errors.append(f"too many days in a row: employee {e}, day {d}")
    return errors


def score(inst, schedule):
    under = sum(map(sum, inst.demand)) - len(schedule)
    wishes = sum((e, d) in inst.requests for e, d, _ in schedule)
    nights = [sum(a == e and s == NIGHT for a, _, s in schedule) for e in inst.employees]
    weekends = [sum(a == e and is_weekend(d) for a, d, _ in schedule) for e in inst.employees]
    fairness = max(nights) - min(nights) + max(weekends) - min(weekends)
    return W_UNDER * under + W_REQUEST * wishes + W_FAIR * fairness
