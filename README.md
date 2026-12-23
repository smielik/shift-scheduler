# Shift scheduling: CP-SAT vs. MIP

Assigns early, late and night shifts to employees. The same problem is modelled
with constraint programming (CP-SAT) and as a mixed-integer program (SCIP),
both through Google OR-Tools, and every solution is re-checked in plain Python.

## Run

With `uv` (installs the dependencies on the fly):

```bash
uv run --no-project --with-requirements requirements.txt main.py                # CP-SAT, 12 people, 14 days
uv run --no-project --with-requirements requirements.txt main.py --solver mip
uv run --no-project --with-requirements requirements.txt main.py --benchmark
uv run --no-project --with-requirements requirements.txt python -m pytest
```

With `pip`, ideally inside a virtual environment:

```bash
pip install -r requirements.txt
python main.py
python main.py --solver mip
python main.py --benchmark
python -m pytest
```

## Model

Decision variable: `x[e,d,s] = 1` if employee `e` works shift `s` on day `d`.

Hard rules
- at most one shift per person per day
- at least 11 h rest (no late→early, night→early, night→late)
- weekly contract hours (40 or 24)
- at most 6 working days in a row
- at least one qualified lead per shift
- never more people than demanded

Soft goals (minimised)
- 100 × unfilled positions
- 5 × shifts on a requested day off
- 10 × (max − min) night shifts, plus the same for weekend shifts

Understaffing is soft so that a shortage shows up in the plan. The lead rule is
hard, so too few qualified people makes the problem infeasible.

## Results

One synthetic instance per size (seed 1, 14 days, 30 s limit). Timings depend
on the machine and vary between runs.

| employees | CP-SAT | SCIP | objective (both optimal) |
|---|---|---|---|
| 12 | 0.3 s | 1.2 s | 30 |
| 24 | 1.5 s | 2.9 s | 10 |
| 48 | 5.7 s | 5.1 s | 10 |

CP-SAT was faster on the two smaller instances; at 48 they were similar. This is
too little data for a general ranking. CP-SAT used 8 workers, SCIP its defaults.

## Limitations

- Simplified rules, not a full implementation of German working time law
  (no breaks, Sunday compensation or 24-week averaging) or collective agreements
- No history from the previous planning period
- Nothing rewards stable shift blocks, so plans can jump between shift types
- Synthetic data; fairness does not adjust for part-time contracts
