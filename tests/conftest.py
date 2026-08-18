import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# make project root importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def sales_df():
    return pd.DataFrame({
        "Order_ID": [f"ORD-{i}" for i in range(1, 21)],
        "Order_Date": pd.date_range("2024-01-01", periods=20, freq="15D"),
        "Region": ["North", "South", "East", "West"] * 5,
        "Category": ["Electronics", "Furniture"] * 10,
        "Customer_ID": [f"CUST-{i % 5}" for i in range(20)],
        "Revenue": np.linspace(1000, 5000, 20),
        "Profit": np.linspace(100, 900, 20),
    })


@pytest.fixture
def empty_df():
    return pd.DataFrame()


@pytest.fixture
def one_column_df():
    return pd.DataFrame({"A": [1, 2, 3, 4, 5]})


@pytest.fixture
def all_null_df():
    return pd.DataFrame({"A": [None, None, None], "B": [np.nan, np.nan, np.nan]})


@pytest.fixture
def duplicate_df():
    return pd.DataFrame({"A": [1, 1, 2, 2, 3], "B": ["x", "x", "y", "y", "z"]})


@pytest.fixture
def mixed_types_df():
    return pd.DataFrame({"A": [1, "two", 3.0, "4", None]})
