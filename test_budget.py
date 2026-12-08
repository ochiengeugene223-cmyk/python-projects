from budget import category_totals, totals


def test_category_totals_adds_same_category():
    entries = [
        {"type": "expense", "category": "food", "amount": 100},
        {"type": "expense", "category": "food", "amount": 50},
    ]
    assert category_totals(entries) == {"food": 150}


def test_category_totals_ignores_income():
    entries = [
        {"type": "income", "category": "salary", "amount": 5000},
        {"type": "expense", "category": "rent", "amount": 800},
    ]
    assert category_totals(entries) == {"rent": 800}


def test_category_totals_empty():
    assert category_totals([]) == {}
def test_totals():
    entries = [
        {"type": "income", "category": "salary", "amount": 5000},
        {"type": "expense", "category": "food", "amount": 250},
     ]
    assert totals(entries) == (5000, 250)