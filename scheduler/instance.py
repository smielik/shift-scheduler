"""Problem data shared by both solvers and the checker."""
import random
from dataclasses import dataclass

SHIFTS = ("early", "late", "night")   # 06-14, 14-22, 22-06
EARLY, LATE, NIGHT = range(3)
SHIFT_HOURS = 8
# (shift on day d, shift on day d+1) pairs leaving less than 11 h rest
FORBIDDEN = ((LATE, EARLY), (NIGHT, EARLY), (NIGHT, LATE))
MAX_CONSECUTIVE = 6
W_UNDER, W_REQUEST, W_FAIR = 100, 5, 10   # objective weights


@dataclass(frozen=True)
class Instance:
    days: int
    max_hours: tuple      # weekly contract hours per employee
    qualified: frozenset  # employees allowed to lead a shift
    demand: tuple         # demand[day][shift] = headcount
    requests: frozenset   # (employee, day) wishes for a day off

    @property
    def employees(self):
        return range(len(self.max_hours))


def is_weekend(day):
    return day % 7 >= 5       # day 0 is a Monday


def generate(n=12, days=14, seed=1):
    rng = random.Random(seed)
    scale = n / 12
    base = {False: (3, 2, 2), True: (2, 2, 1)}
    demand = tuple(tuple(max(1, round(x * scale)) for x in base[is_weekend(d)])
                   for d in range(days))
    max_hours = tuple(24 if e % 4 == 3 else 40 for e in range(n))
    qualified = frozenset(e for e in range(n) if e % 4 < 2)
    requests = frozenset((e, d) for e in range(n)
                         for d in rng.sample(range(days), min(2, days)))
    return Instance(days, max_hours, qualified, demand, requests)
