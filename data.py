"""
Placeholder data functions.

Replace the bodies of these functions with your real data source
(Supabase queries, CSV reads, whatever Payaman Checker already uses).
Keep the function names and return shapes the same and the rest of
the app keeps working without changes.
"""

import pandas as pd


def get_monthly_summary():
    """Return a dict with this month's income, expenses, and savings."""
    # TODO: replace with a real query, e.g. Supabase monthly_summary view
    return {
        "income": 45200,
        "income_delta": "+6.2%",
        "expenses": 31850,
        "expenses_delta": "+3.1%",
        "savings": 13350,
        "savings_delta": "+11.4%",
    }


def get_top_categories():
    """Return a list of (category_name, amount) tuples."""
    # TODO: replace with a real query
    return [
        ("Groceries", 8400),
        ("Transport", 5100),
        ("Utilities", 4200),
    ]


def get_trend_data():
    """Return a DataFrame with monthly income/expense history for charting."""
    # TODO: replace with a real query
    return pd.DataFrame(
        {
            "income": [40000, 42000, 45200],
            "expenses": [28000, 30000, 31850],
        },
        index=["May", "Jun", "Jul"],
    )


def get_transactions():
    """Return a DataFrame of individual transactions."""
    # TODO: replace with a real query
    return pd.DataFrame(
        [
            {"date": "2026-07-15", "category": "Groceries", "amount": -1200, "note": "Weekly shop"},
            {"date": "2026-07-14", "category": "Salary", "amount": 45200, "note": "Monthly pay"},
            {"date": "2026-07-12", "category": "Transport", "amount": -350, "note": "Grab rides"},
        ]
    )


def save_transaction(date, category, amount, note):
    """Persist a new transaction. Wire this to your real storage."""
    # TODO: insert into Supabase / DB
    pass


def get_budgets():
    """Return a list of (category, budget_amount, spent_amount)."""
    # TODO: replace with a real query
    return [
        ("Groceries", 10000, 8400),
        ("Transport", 6000, 5100),
        ("Utilities", 5000, 4200),
    ]
