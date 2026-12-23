import pytest

from scheduler import checker, cpsat, mip
from scheduler.instance import EARLY, LATE, Instance, generate


@pytest.mark.parametrize("solve", [cpsat.solve, mip.solve])
def test_solution_is_valid_and_score_matches(solve):
    inst = generate(12, 7)
    r = solve(inst, 20)
    assert r["schedule"] is not None
    assert checker.violations(inst, r["schedule"]) == []
    assert checker.score(inst, r["schedule"]) == r["objective"]


def test_solvers_agree_on_optimum():
    inst = generate(12, 7)
    a, b = cpsat.solve(inst, 30), mip.solve(inst, 30)
    assert a["status"] == b["status"] == "OPTIMAL"
    assert a["objective"] == b["objective"]


@pytest.mark.parametrize("solve", [cpsat.solve, mip.solve])
def test_too_few_shift_leads_is_infeasible(solve):
    # 8 people: 4 leads give at most 20 shifts a week, 21 are needed
    assert solve(generate(8, 7), 30)["status"] == "INFEASIBLE"


def test_checker_detects_short_rest():
    inst = Instance(2, (40,), frozenset({0}), ((0, 1, 0), (1, 0, 0)), frozenset())
    errors = checker.violations(inst, {(0, 0, LATE), (0, 1, EARLY)})
    assert any("rest" in e for e in errors)
