"""Light sanity checks on the cleaned SQLite data used by the notebook and dashboard."""

import sqlite3
from pathlib import Path

import pandas as pd
import pytest

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "superstore.db"
REQUIRED_COLUMNS = {
    "Order ID", "Order Date", "Region", "Category", "Sub-Category",
    "Product Name", "Sales", "Quantity", "Discount", "Profit",
}


@pytest.fixture(scope="module")
def orders() -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql("SELECT * FROM orders", conn)


def test_orders_table_has_rows(orders):
    assert len(orders) > 0


def test_required_columns_present(orders):
    assert REQUIRED_COLUMNS <= set(orders.columns)


@pytest.mark.parametrize("column", ["Sales", "Profit", "Region", "Sub-Category"])
def test_no_missing_values_in_key_columns(orders, column):
    assert orders[column].notna().all()


def test_sales_are_non_negative(orders):
    assert (orders["Sales"] >= 0).all()


def test_discount_is_a_fraction(orders):
    assert orders["Discount"].between(0, 1).all()


def test_dashboard_aggregation_columns():
    """The groupby used in app.py must work on this data."""
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql("SELECT * FROM orders", conn)
    summary = df.groupby(["Region", "Sub-Category"]).agg(
        total_sales=("Sales", "sum"), total_profit=("Profit", "sum")
    )
    assert not summary.empty
