import argparse

from scheduler import checker, cpsat, mip
from scheduler.instance import generate

SOLVERS = {"cpsat": cpsat.solve, "mip": mip.solve}


def show(inst, schedule):
    plan = {(e, d): "ELN"[s] for e, d, s in schedule}
    print("emp  " + " ".join("MTWTFSS"[d % 7] for d in range(inst.days)))
    for e in inst.employees:
        print(f"{e:>3}{'*' if e in inst.qualified else ' '} "
              + " ".join(plan.get((e, d), ".") for d in range(inst.days)))


def run(name, inst, limit):
    r = SOLVERS[name](inst, limit)
    if r["schedule"] is not None:
        errors = checker.violations(inst, r["schedule"])
        assert not errors, errors
        assert checker.score(inst, r["schedule"]) == r["objective"]
    return r


def main():
    p = argparse.ArgumentParser(description="Shift scheduling demo")
    p.add_argument("--solver", choices=SOLVERS, default="cpsat")
    p.add_argument("--employees", type=int, default=12)
    p.add_argument("--days", type=int, default=14)
    p.add_argument("--time-limit", type=float, default=30)
    p.add_argument("--benchmark", action="store_true")
    a = p.parse_args()
    if a.benchmark:
        print("| employees | solver | status | objective | bound | seconds |")
        print("|---|---|---|---|---|---|")
        for n in (12, 24, 48):
            inst = generate(n, a.days)
            for name in SOLVERS:
                r = run(name, inst, a.time_limit)
                bound = "-" if r["bound"] is None else f"{r['bound']:.0f}"
                print(f"| {n} | {name} | {r['status']} | {r['objective']} | {bound} "
                      f"| {r['seconds']:.1f} |", flush=True)
        return
    inst = generate(a.employees, a.days)
    r = run(a.solver, inst, a.time_limit)
    print(f"{r['status']}  objective={r['objective']}  time={r['seconds']:.1f}s")
    if r["schedule"] is not None:
        show(inst, r["schedule"])


if __name__ == "__main__":
    main()
