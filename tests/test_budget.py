import pytest

from services.budget_service import calculate_budget_plan, evaluate_budget


def test_budget_allocation_sums_exactly():
    plan = calculate_budget_plan(5_000_000, 3)
    assert plan["nights"] == 2
    assert sum(plan["allocation"].values()) == 5_000_000
    assert plan["limits"]["hotel_per_night"] == 750_000


def test_budget_one_day_trip_has_no_hotel():
    plan = calculate_budget_plan(1_500_000, 1)
    assert plan["nights"] == 0
    assert plan["allocation"]["hotel"] == 0
    assert plan["limits"]["hotel_per_night"] == 0


def test_budget_rejects_invalid_input():
    with pytest.raises(ValueError):
        calculate_budget_plan(0, 3)
    with pytest.raises(ValueError):
        calculate_budget_plan(1_000_000, 0)


def test_evaluate_budget():
    ok = evaluate_budget(5_000_000, 4_500_000)
    assert ok["is_within_budget"] is True
    assert ok["difference"] == 500_000

    over = evaluate_budget(5_000_000, 5_800_000)
    assert over["is_within_budget"] is False
    assert over["difference"] == -800_000