import pytest
from expense_tracker import (
    validate_amount,
    save_expense,
    load_expenses,
    calculate_total_spent,
    calculate_category_totals,
    calculate_remaining_budget,
)


def test_validate_amount():
    """Verify validate_amount parses valid numbers and rejects invalid ones."""
    assert validate_amount("25") == 25.00
    assert validate_amount("19.995") == 20.00
    assert validate_amount("  42.5 ") == 42.50

    with pytest.raises(ValueError):
        validate_amount("0")

    with pytest.raises(ValueError):
        validate_amount("-15.50")

    with pytest.raises(ValueError):
        validate_amount("abc")


def test_calculate_total_spent():
    """Verify calculate_total_spent sums expense amounts accurately."""
    sample_expenses = [
        {"date": "2026-11-25", "category": "Food", "description": "Groceries", "amount": 45.50},
        {"date": "2026-11-26", "category": "Transport", "description": "Bus pass", "amount": 12.25},
        {"date": "2026-11-27", "category": "Food", "description": "Lunch", "amount": 8.75},
    ]
    assert calculate_total_spent(sample_expenses) == 66.50
    assert calculate_total_spent([]) == 0.00


def test_calculate_category_totals():
    """Verify calculate_category_totals groups and sums amounts by category."""
    sample_expenses = [
        {"date": "2026-11-25", "category": "Food", "description": "Groceries", "amount": 45.50},
        {"date": "2026-11-26", "category": "Transport", "description": "Bus pass", "amount": 12.25},
        {"date": "2026-11-27", "category": "Food", "description": "Lunch", "amount": 8.75},
    ]
    totals = calculate_category_totals(sample_expenses)
    assert totals == {"Food": 54.25, "Transport": 12.25}
    assert calculate_category_totals([]) == {}


def test_calculate_remaining_budget():
    """Verify calculate_remaining_budget handles both positive and negative balances."""
    assert calculate_remaining_budget(1000.00, 325.40) == 674.60
    assert calculate_remaining_budget(500.00, 500.00) == 0.00
    assert calculate_remaining_budget(400.00, 455.25) == -55.25


def test_save_and_load_expenses(tmp_path):
    """Verify save_expense writes CSV rows that load_expenses reads back properly."""
    test_csv = tmp_path / "test_expenses.csv"
    save_expense(test_csv, "2026-11-27", "Utilities", "Electricity bill", 75.00)
    save_expense(test_csv, "2026-11-27", "Food", "Coffee", 4.50)

    loaded = load_expenses(test_csv)
    assert len(loaded) == 2
    assert loaded["category"] == "Utilities"
    assert loaded["amount"] == 75.00
    assert loaded["description"] == "Coffee"
    assert loaded["amount"] == 4.50


pytest.main(["-v", "--tb=line", "-rN", _file_])