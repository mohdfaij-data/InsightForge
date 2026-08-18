import pandas as pd
import numpy as np

from core.schema_detector import detect_schema
from analytics.chart_intelligence import build_dashboard_recommendations


def test_full_dataset_gets_all_slots(sales_df):
    schema = detect_schema(sales_df)
    recs = build_dashboard_recommendations(sales_df, schema)
    assert recs["trend"] is not None
    assert recs["breakdown"] is not None
    assert recs["relationship"] is not None


def test_prefers_business_dimension_over_low_cardinality():
    df = pd.DataFrame({
        "Department": ["Eng", "Sales", "HR", "Finance", "Eng", "Sales"] * 5,
        "Attrition": (["Yes", "No"] * 15),
        "Salary": np.linspace(40000, 90000, 30),
    })
    schema = detect_schema(df)
    recs = build_dashboard_recommendations(df, schema)
    assert recs["breakdown"] is not None
    assert recs["breakdown"].x == "Department"  # not the lower-cardinality Attrition


def test_no_date_column_returns_none_trend(sales_df):
    df = sales_df.drop(columns=["Order_Date"])
    schema = detect_schema(df)
    recs = build_dashboard_recommendations(df, schema)
    assert recs["trend"] is None


def test_mostly_categorical_dataset_degrades_gracefully():
    df = pd.DataFrame({
        "A": ["x", "y", "z"] * 10,
        "B": ["p", "q"] * 15,
        "C": ["m", "n", "o"] * 10,
    })
    schema = detect_schema(df)
    recs = build_dashboard_recommendations(df, schema)
    # No numeric columns at all -> every slot must be None, never raise
    assert all(v is None for v in recs.values())


def test_empty_dataframe_does_not_raise(empty_df):
    schema = detect_schema(empty_df)
    recs = build_dashboard_recommendations(empty_df, schema)
    assert all(v is None for v in recs.values())


def test_correlation_requires_three_numeric_columns():
    df = pd.DataFrame({"A": range(10), "B": range(10)})
    schema = detect_schema(df)
    recs = build_dashboard_recommendations(df, schema)
    assert recs["correlation"] is None

    df2 = df.assign(C=range(10))
    schema2 = detect_schema(df2)
    recs2 = build_dashboard_recommendations(df2, schema2)
    assert recs2["correlation"] is not None


def test_relationship_falls_back_to_box_plot_with_one_numeric():
    df = pd.DataFrame({
        "Category": ["A", "B", "C"] * 10,
        "Value": np.random.default_rng(1).uniform(10, 100, 30),
    })
    schema = detect_schema(df)
    recs = build_dashboard_recommendations(df, schema)
    assert recs["relationship"] is not None
    assert recs["relationship"].chart_type == "Box"
